from sqlalchemy.orm import Session
from app.models.entities import Application, ModernizationAssessment


STRATEGIES = [
    "Retain and optimize on IBM Z",
    "Modernize on IBM Z",
    "Integrate with cloud services",
    "Consider selective workload migration",
    "Conduct further assessment",
]


def assess_modernization(db: Session, tenant_id: str) -> list[dict]:
    apps = db.query(Application).filter(Application.tenant_id == tenant_id).all()
    if not apps:
        return []

    db.query(ModernizationAssessment).filter(ModernizationAssessment.tenant_id == tenant_id).delete()
    results = []

    for app in apps:
        constraints = []
        risks = []
        missing = []

        if app.latency_sensitivity == "High" and app.availability_req_pct >= 99.95:
            constraints.append("Ultra-low latency & >=99.95% availability SLA tied to CICS/IBM Z sysplex.")
        if app.integration_coupling == "Tight":
            constraints.append(f"Tight coupling to {app.database_tech} and {app.transaction_manager} shared data structures.")
        if app.database_tech == "IMS":
            constraints.append("Hierarchical IMS DB dependencies increase replatforming complexity.")

        # Transparent, non-biased strategy selection (never auto-recommends cloud migration)
        if app.criticality == "Tier-1" and app.integration_coupling == "Tight" and app.latency_sensitivity == "High":
            strategy = "Retain and optimize on IBM Z"
            rationale = (
                f"{app.name} ({app.app_code}) is a Tier-1 {app.primary_language}/{app.database_tech}/{app.transaction_manager} "
                f"workload requiring {app.availability_req_pct}% availability and low latency. "
                "Replatforming carries high business risk; focus on DB2/CICS tuning, 4HRA MSU optimization, and DevOps automation on IBM Z."
            )
            bv_score = 82.0
            cx_score = 88.0
            conf = "High"
            risks = ["High cutover risk if migrated off IBM Z", "Data gravity and CICS/DB2 coupling"]
        elif app.criticality == "Tier-1" or (app.database_tech == "DB2" and app.integration_coupling == "Moderate"):
            strategy = "Integrate with cloud services"
            rationale = (
                f"{app.name} ({app.app_code}) has core system-of-record logic on {app.database_tech}/{app.transaction_manager} "
                "but moderate coupling suitable for z/OS Connect API enablement and hybrid cloud integration."
            )
            bv_score = 86.0
            cx_score = 52.0
            conf = "High"
            risks = ["API latency overhead if chatty calls are not batched", "RACF-to-OAuth2 identity propagation"]
        elif app.primary_language == "COBOL" and app.database_tech == "VSAM" and app.criticality == "Tier-2":
            strategy = "Modernize on IBM Z"
            rationale = (
                f"{app.name} ({app.app_code}) runs on COBOL/VSAM with moderate coupling. "
                "Modernizing VSAM datasets to DB2 and refactoring COBOL modules with IBM Wazi/DevOps on IBM Z reduces batch I/O bottlenecks without migration risk."
            )
            bv_score = 78.0
            cx_score = 48.0
            conf = "High"
            risks = ["VSAM-to-DB2 schema conversion testing effort"]
        elif app.criticality == "Tier-3" and app.integration_coupling == "Loose" and app.latency_sensitivity == "Low":
            strategy = "Consider selective workload migration"
            rationale = (
                f"{app.name} ({app.app_code}) is a Tier-3, loosely coupled batch/archive workload ({app.annual_msu_share_pct}% MSU share) "
                "with low latency sensitivity, making it a viable candidate for selective off-host/cloud migration after TCO validation."
            )
            bv_score = 72.0
            cx_score = 38.0
            conf = "Medium"
            risks = ["EBCDIC-to-UTF8 data conversion", "Cross-platform scheduling orchestration"]
            missing = ["Exact third-party utility licensing cost", "Downstream archival retention compliance rules"]
        else:
            strategy = "Conduct further assessment"
            rationale = (
                f"{app.name} ({app.app_code}) requires deeper dependency mapping (SMF Type 30/101 & source code call-graph analysis) "
                "before committing to a modernization target."
            )
            bv_score = 65.0
            cx_score = 60.0
            conf = "Medium"
            risks = ["Undocumented batch/CICS copybook dependencies"]
            missing = ["Complete copybook inventory", "Peak transaction volume telemetry"]

        ma = ModernizationAssessment(
            tenant_id=tenant_id,
            application_id=app.id,
            strategy=strategy,
            strategy_rationale=rationale,
            technical_constraints_json=constraints,
            risks_json=risks,
            missing_info_json=missing,
            business_value_score=bv_score,
            complexity_score=cx_score,
            confidence_level=conf,
            is_simulated=app.is_simulated,
        )
        db.add(ma)
        results.append({
            "id": ma.id,
            "application_id": app.id,
            "app_code": app.app_code,
            "app_name": app.name,
            "criticality": app.criticality,
            "tech_stack": f"{app.primary_language} / {app.database_tech} / {app.transaction_manager}",
            "msu_share_pct": app.annual_msu_share_pct,
            "strategy": strategy,
            "strategy_rationale": rationale,
            "technical_constraints": constraints,
            "risks": risks,
            "missing_information": missing,
            "business_value_score": bv_score,
            "complexity_score": cx_score,
            "confidence_level": conf,
            "is_simulated": app.is_simulated,
        })

    db.commit()
    return results
