from collections import defaultdict
from typing import Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session
from app.models.entities import Application, Incident


RUNBOOK_MAP = {
    "JES2": "zos_jes2_batch_runbook.md — Inspect SYSOUT/CEEDUMP, validate input datasets, apply checkpoint restart.",
    "DB2": "db2_cics_performance_guide.md — Check DB2 RUNSTATS, buffer pool hit ratio, and IFCID 002/EXPLAIN.",
    "CICS": "db2_cics_performance_guide.md — Review CICS MXT, EDSALIM, DFHSM0131 SOS alerts, and DB2CONN thread reuse.",
    "RACF": "racf_security_compliance_ops.md — Verify SMF Type 80 audit trail and self-service password/access workflow.",
    "VSAM": "smf_capacity_msu_optimization.md — Check LISTCAT CI/CA splits and schedule IDCAMS REORG.",
}


def analyze_incidents(
    db: Session,
    tenant_id: str,
    subsystem: Optional[str] = None,
    severity: Optional[str] = None,
) -> dict:
    q = db.query(Incident).filter(Incident.tenant_id == tenant_id)
    if subsystem:
        q = q.filter(Incident.subsystem == subsystem)
    if severity:
        q = q.filter(Incident.severity == severity)
    incidents = q.order_by(Incident.created_at.desc()).all()

    if not incidents:
        return {"incidents": [], "clusters": [], "summary": {"total": 0, "insufficient_data": True}, "findings": []}

    app_map = {a.id: a.name for a in db.query(Application).filter(Application.tenant_id == tenant_id).all()}

    # TF-IDF cosine similarity clustering to group incidents from the same underlying issue
    corpus = [f"{inc.subsystem} {inc.category} {inc.title} {inc.description}" for inc in incidents]
    clusters: list[dict] = []
    assigned = set()

    if len(corpus) >= 2:
        vec = TfidfVectorizer(stop_words="english")
        mat = vec.fit_transform(corpus)
        sim = cosine_similarity(mat)
        for i, inc in enumerate(incidents):
            if i in assigned:
                continue
            members = [j for j in range(len(incidents)) if sim[i, j] >= 0.52]
            for m in members:
                assigned.add(m)
            if len(members) >= 2:
                member_incs = [incidents[m] for m in members]
                avg_sim = float(sum(sim[i, m] for m in members) / len(members))
                total_manual_min = sum(x.manual_effort_minutes for x in member_incs)
                clusters.append({
                    "cluster_id": f"CLU-{inc.subsystem}-{len(clusters)+1}",
                    "representative_title": inc.title,
                    "subsystem": inc.subsystem,
                    "category": inc.category,
                    "incident_count": len(member_incs),
                    "incident_keys": [x.incident_key for x in member_incs],
                    "similarity_confidence": round(avg_sim, 2),
                    "total_manual_effort_hours": round(total_manual_min / 60.0, 2),
                    "recommended_runbook": RUNBOOK_MAP.get(inc.subsystem, "General Mainframe Operations Runbook"),
                    "problem_hypothesis": f"Recurring {inc.subsystem} {inc.category} pattern across {len(member_incs)} tickets; indicates systemic root cause rather than isolated event.",
                })

    by_subsystem = defaultdict(int)
    by_severity = defaultdict(int)
    for inc in incidents:
        by_subsystem[inc.subsystem] += 1
        by_severity[inc.severity] += 1

    findings = []
    for clu in clusters:
        if clu["incident_count"] >= 4:
            findings.append({
                "module": "incident",
                "title": f"Recurring Incident Cluster ({clu['incident_count']}x): {clu['representative_title']}",
                "description": f"Identified {clu['incident_count']} correlated incidents ({', '.join(clu['incident_keys'][:5])}) sharing {int(clu['similarity_confidence']*100)}% textual/telemetry similarity.",
                "evidence": [
                    f"Cluster ID {clu['cluster_id']}: {clu['incident_count']} correlated tickets",
                    f"Manual effort consumed: {clu['total_manual_effort_hours']} hours",
                    f"Matched runbook: {clu['recommended_runbook']}",
                ],
                "affected_system": f"{clu['subsystem']} Subsystem",
                "probable_root_cause": clu["problem_hypothesis"],
                "operational_impact": f"Consumed {clu['total_manual_effort_hours']} hours of repetitive L1/L2 triage.",
                "business_impact": "Increases MTTR and diverts skilled Mainframe engineers from proactive optimization.",
                "confidence_score": clu["similarity_confidence"],
                "confidence_level": "High" if clu["similarity_confidence"] >= 0.75 else "Medium",
                "recommended_action": f"Create Problem Record for {clu['cluster_id']} and automate L1/L2 triage via {clu['recommended_runbook']}.",
                "required_human_validation": "Service Delivery Manager & Problem Manager to review Problem Record and approve automation.",
                "fact_type": "Analytical Inference",
                "manual_hours_saved_monthly": round(clu["total_manual_effort_hours"] * 0.65, 1),
                "msu_saved_monthly": 0.0,
            })

    return {
        "incidents": [
            {
                "id": inc.id,
                "incident_key": inc.incident_key,
                "title": inc.title,
                "category": inc.category,
                "severity": inc.severity,
                "subsystem": inc.subsystem,
                "application": app_map.get(inc.application_id, "Shared"),
                "status": inc.status,
                "manual_effort_minutes": inc.manual_effort_minutes,
                "recommended_runbook": RUNBOOK_MAP.get(inc.subsystem, "Standard Ops Runbook"),
                "created_at": inc.created_at.isoformat(),
                "is_simulated": inc.is_simulated,
            }
            for inc in incidents
        ],
        "clusters": clusters,
        "summary": {
            "total": len(incidents),
            "open_count": sum(1 for i in incidents if i.status != "Resolved"),
            "recurring_clusters": len(clusters),
            "by_subsystem": dict(by_subsystem),
            "by_severity": dict(by_severity),
            "insufficient_data": False,
        },
        "findings": findings,
    }
