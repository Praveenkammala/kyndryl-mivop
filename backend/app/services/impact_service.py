from sqlalchemy.orm import Session
from app.models.entities import ImpactMetric


def get_impact_summary(db: Session, tenant_id: str) -> dict:
    scenarios = db.query(ImpactMetric).filter(ImpactMetric.tenant_id == tenant_id).all()
    if not scenarios:
        return {"scenarios": [], "totals": {"insufficient_data": True}}

    total_base_min = sum(s.baseline_analysis_min + s.baseline_report_min for s in scenarios)
    total_asst_min = sum(s.assisted_analysis_min + s.assisted_report_min for s in scenarios)
    reduction_pct = round(((total_base_min - total_asst_min) / total_base_min) * 100.0, 1) if total_base_min else 0.0

    return {
        "scenarios": [
            {
                "id": s.id,
                "scenario_name": s.scenario_name,
                "baseline_analysis_min": s.baseline_analysis_min,
                "assisted_analysis_min": s.assisted_analysis_min,
                "baseline_report_min": s.baseline_report_min,
                "assisted_report_min": s.assisted_report_min,
                "recurring_incidents_detected": s.recurring_incidents_detected,
                "batch_patterns_detected": s.batch_patterns_detected,
                "recommendations_accepted": s.recommendations_accepted,
                "measured_hours_saved": s.measured_hours_saved,
                "estimated_cost_savings": s.estimated_cost_savings,
                "measurement_type": s.measurement_type,
            }
            for s in scenarios
        ],
        "totals": {
            "total_baseline_minutes": round(total_base_min, 1),
            "total_assisted_minutes": round(total_asst_min, 1),
            "time_reduction_pct": reduction_pct,
            "total_measured_hours_saved": round(sum(s.measured_hours_saved for s in scenarios), 1),
            "total_estimated_cost_savings": round(sum(s.estimated_cost_savings for s in scenarios), 2),
            "disclaimer": "Controlled test scenario metrics clearly separated from production customer outcomes.",
        },
    }
