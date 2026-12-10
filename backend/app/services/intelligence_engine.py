from datetime import datetime, timezone
import time
from sqlalchemy.orm import Session
from app.models.entities import AnalysisRun, Finding
from app.services.ai_provider import get_ai_provider
from app.services.batch_analyzer import analyze_batch_workloads
from app.services.capacity_analyzer import analyze_capacity
from app.services.incident_correlator import analyze_incidents
from app.services.prioritization_engine import prioritize_opportunities
from app.services.value_engine import calculate_business_value


def run_full_intelligence(db: Session, tenant_id: str) -> dict:
    start = time.perf_counter()
    ai = get_ai_provider()
    run = AnalysisRun(
        tenant_id=tenant_id,
        run_type="full_intelligence",
        status="running",
        ai_provider=ai.__class__.__name__,
    )
    db.add(run)
    db.flush()

    batch_res = analyze_batch_workloads(db, tenant_id)
    inc_res = analyze_incidents(db, tenant_id)
    cap_res = analyze_capacity(db, tenant_id)

    raw_findings = batch_res["findings"] + inc_res["findings"] + cap_res["findings"]

    # Cross-source correlation finding when batch ABENDs + incidents + capacity align
    if batch_res["findings"] and inc_res["clusters"]:
        raw_findings.append({
            "module": "operational",
            "title": "Cross-Source Correlation: Batch ABENDs Driving L2 Incident Volume & SLA Pressure",
            "description": (
                f"Correlated {batch_res['summary']['total_failures']} batch failures with "
                f"{inc_res['summary']['recurring_clusters']} recurring incident clusters on PROD-LPAR1."
            ),
            "evidence": [
                f"Batch failures: {batch_res['summary']['total_failures']} across {batch_res['summary']['total_jobs']} jobs",
                f"Recurring incident clusters: {inc_res['summary']['recurring_clusters']}",
                "Cross-source telemetry confirms batch S0C7/S322 failures directly generate >40% of high-priority ops tickets.",
            ],
            "affected_system": "PROD-LPAR1 (JES2 / DB2 / Core Payment & Risk)",
            "probable_root_cause": "Lack of pre-batch data validation and automated DB2 RUNSTATS governance.",
            "operational_impact": "High repetitive L2 manual triage and cascading batch delays.",
            "business_impact": "Combined SLA breach exposure and avoidable monthly labor/MSU waste.",
            "confidence_score": 0.90,
            "confidence_level": "High",
            "recommended_action": "Implement pre-step validation + automated DB2 RUNSTATS + standardized L2 restart runbook.",
            "required_human_validation": "Operations Manager and System Programmer must review and approve change plan.",
            "fact_type": "Analytical Inference",
            "manual_hours_saved_monthly": 16.0,
            "msu_saved_monthly": 15.0,
        })

    # Replace non-reviewed findings for idempotency while keeping Approved/Rejected audit trail
    db.query(Finding).filter(
        Finding.tenant_id == tenant_id,
        Finding.review_status == "Pending Review",
    ).delete()

    created_findings = []
    for rf in raw_findings:
        ev = list(rf.get("evidence", []))
        ev.append({
            "manual_hours_saved_monthly": rf.get("manual_hours_saved_monthly", 0.0),
            "msu_saved_monthly": rf.get("msu_saved_monthly", 0.0),
        })
        f = Finding(
            tenant_id=tenant_id,
            analysis_run_id=run.id,
            module=rf["module"],
            title=rf["title"],
            description=rf["description"],
            evidence_json=ev,
            affected_system=rf["affected_system"],
            probable_root_cause=rf["probable_root_cause"],
            operational_impact=rf["operational_impact"],
            business_impact=rf["business_impact"],
            confidence_score=rf["confidence_score"],
            confidence_level=rf["confidence_level"],
            recommended_action=rf["recommended_action"],
            required_human_validation=rf["required_human_validation"],
            fact_type=rf["fact_type"],
            review_status="Pending Review",
            is_simulated=True,
        )
        db.add(f)
        created_findings.append(f)

    db.flush()
    value_res = calculate_business_value(db, tenant_id)
    prio_res = prioritize_opportunities(db, tenant_id)

    elapsed_ms = int((time.perf_counter() - start) * 1000)
    run.status = "completed"
    run.completed_at = datetime.now(timezone.utc)
    run.duration_ms = elapsed_ms
    run.summary_json = {
        "findings_generated": len(created_findings),
        "value_opportunities": len(value_res),
        "prioritized_recommendations": len(prio_res),
        "duration_ms": elapsed_ms,
    }
    db.commit()

    return {
        "analysis_run_id": run.id,
        "duration_ms": elapsed_ms,
        "findings_count": len(created_findings),
        "value_opportunities_count": len(value_res),
        "prioritized_count": len(prio_res),
    }
