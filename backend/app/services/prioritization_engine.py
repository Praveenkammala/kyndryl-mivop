from typing import Optional
from sqlalchemy.orm import Session
from app.models.entities import Finding, Recommendation


DEFAULT_WEIGHTS = {
    "business_impact": 0.25,
    "operational_impact": 0.20,
    "cost_savings": 0.20,
    "risk_reduction": 0.15,
    "feasibility": 0.10,
    "effort_inverse": 0.10,
}


def prioritize_opportunities(
    db: Session,
    tenant_id: str,
    weights: Optional[dict[str, float]] = None,
) -> list[dict]:
    w = {**DEFAULT_WEIGHTS, **(weights or {})}
    findings = db.query(Finding).filter(Finding.tenant_id == tenant_id).all()
    if not findings:
        return []

    db.query(Recommendation).filter(Recommendation.tenant_id == tenant_id).delete()
    items = []

    for f in findings:
        biz = 88.0 if f.module in {"batch", "capacity"} else 76.0
        ops = 85.0 if f.confidence_score >= 0.85 else 72.0
        cost = 82.0 if f.module in {"capacity", "batch"} else 68.0
        risk = 90.0 if "ABEND" in f.title or "Pressure" in f.title else 74.0
        effort = 35.0 if f.module == "incident" else 48.0
        feasibility = round(f.confidence_score * 100.0, 1)

        score = round(
            biz * w["business_impact"]
            + ops * w["operational_impact"]
            + cost * w["cost_savings"]
            + risk * w["risk_reduction"]
            + feasibility * w["feasibility"]
            + (100.0 - effort) * w["effort_inverse"],
            1,
        )
        if score >= 82.0:
            tier = "Critical"
        elif score >= 74.0:
            tier = "High"
        elif score >= 62.0:
            tier = "Medium"
        else:
            tier = "Low"

        rec = Recommendation(
            tenant_id=tenant_id,
            finding_id=f.id,
            title=f.recommended_action[:250],
            action_type="Automation" if f.module == "incident" else "Optimization",
            priority_tier=tier,
            priority_score=score,
            business_impact_score=biz,
            operational_impact_score=ops,
            cost_savings_score=cost,
            risk_reduction_score=risk,
            effort_score=effort,
            feasibility_score=feasibility,
            time_to_benefit_weeks=4 if effort < 40 else 8,
            status="Accepted" if f.review_status == "Approved" else "Proposed",
        )
        db.add(rec)
        items.append({
            "id": rec.id,
            "finding_id": f.id,
            "finding_title": f.title,
            "module": f.module,
            "title": rec.title,
            "priority_tier": tier,
            "priority_score": score,
            "scores": {
                "business_impact": biz,
                "operational_impact": ops,
                "cost_savings": cost,
                "risk_reduction": risk,
                "feasibility": feasibility,
                "effort": effort,
            },
            "time_to_benefit_weeks": rec.time_to_benefit_weeks,
            "status": rec.status,
            "review_status": f.review_status,
        })

    db.commit()
    items.sort(key=lambda x: x["priority_score"], reverse=True)
    return items
