from sqlalchemy.orm import Session
from app.models.entities import BusinessValueEstimate, CostAssumption, Finding, OperationalActivity


def calculate_business_value(db: Session, tenant_id: str) -> list[dict]:
    assumptions = db.query(CostAssumption).filter(CostAssumption.tenant_id == tenant_id).first()
    findings = db.query(Finding).filter(Finding.tenant_id == tenant_id).all()
    activities = db.query(OperationalActivity).filter(OperationalActivity.tenant_id == tenant_id).all()

    labor_rate = assumptions.labor_rate_hourly if assumptions else None
    msu_cost = assumptions.msu_monthly_cost if assumptions else None
    currency = assumptions.currency if assumptions else "USD"

    # Clear previous modelled estimates before recomputing from current findings/activities
    db.query(BusinessValueEstimate).filter(BusinessValueEstimate.tenant_id == tenant_id).delete()

    results = []

    # 1. Convert Operational Activities (Automation Opportunities)
    for act in activities:
        if not act.automatable:
            continue
        monthly_hours = round((act.frequency_per_month * act.manual_minutes) / 60.0, 2)
        est_hours_saved = round(monthly_hours * 0.70, 2)  # 70% automation capture assumption

        missing = []
        if labor_rate is None:
            missing.append("labor_rate_hourly")

        if missing:
            annual_labor = None
            total_val = None
            insufficient = True
            methodology = "Insufficient data to calculate: missing fully loaded hourly labor rate."
        else:
            annual_labor = round((est_hours_saved * 12.0) * labor_rate, 2)
            total_val = annual_labor
            insufficient = False
            methodology = (
                f"({est_hours_saved} hrs/mo saved [70% of {monthly_hours} hrs/mo] × 12) "
                f"× {currency} {labor_rate}/hr = {currency} {annual_labor:,.2f}/yr"
            )

        bve = BusinessValueEstimate(
            tenant_id=tenant_id,
            finding_id=None,
            title=f"Automate: {act.activity_type}",
            baseline_description=f"{act.frequency_per_month} executions/mo × {act.manual_minutes} min = {monthly_hours} manual hrs/mo",
            affected_workloads="Mainframe Operations & L1/L2 Support",
            manual_hours_saved_monthly=est_hours_saved,
            msu_saved_monthly=0.0,
            annual_labor_savings=annual_labor,
            annual_infra_savings=0.0 if not insufficient else None,
            total_annual_value=total_val,
            calculation_methodology=methodology,
            value_classification="Modelled Estimate",
            insufficient_data=insufficient,
            missing_inputs_json=missing,
            complexity="Low" if act.frequency_per_month >= 50 else "Medium",
            time_to_realize_months=2,
            is_simulated=act.is_simulated,
        )
        db.add(bve)
        results.append(_serialize_bve(bve, currency))

    # 2. Convert Technical Findings with estimated hours / MSU impact
    for f in findings:
        ev = f.evidence_json or []
        # Extract deterministic estimates embedded during analysis or default conservatively
        hrs_saved = 0.0
        msu_saved = 0.0
        for item in ev:
            if isinstance(item, dict):
                hrs_saved = float(item.get("manual_hours_saved_monthly", hrs_saved))
                msu_saved = float(item.get("msu_saved_monthly", msu_saved))

        if hrs_saved == 0.0 and msu_saved == 0.0:
            hrs_saved = 4.0 if f.module in {"batch", "incident"} else 2.0
            msu_saved = 20.0 if f.module == "capacity" else 0.0

        missing = []
        if hrs_saved > 0 and labor_rate is None:
            missing.append("labor_rate_hourly")
        if msu_saved > 0 and msu_cost is None:
            missing.append("msu_monthly_cost")

        if missing:
            annual_labor = None
            annual_infra = None
            total_val = None
            insufficient = True
            methodology = f"Insufficient data to calculate: missing {', '.join(missing)}."
        else:
            annual_labor = round((hrs_saved * 12.0) * (labor_rate or 0.0), 2)
            annual_infra = round((msu_saved * 12.0) * (msu_cost or 0.0), 2)
            total_val = round(annual_labor + annual_infra, 2)
            insufficient = False
            parts = []
            if hrs_saved > 0:
                parts.append(f"Labor: ({hrs_saved} hrs/mo × 12) × {currency} {labor_rate}/hr = {currency} {annual_labor:,.2f}")
            if msu_saved > 0:
                parts.append(f"Infra: ({msu_saved} MSU/mo × 12) × {currency} {msu_cost}/MSU = {currency} {annual_infra:,.2f}")
            methodology = " | ".join(parts)

        classification = "Measured Savings" if f.review_status == "Approved" else "Modelled Estimate"
        bve = BusinessValueEstimate(
            tenant_id=tenant_id,
            finding_id=f.id,
            title=f"Value Opportunity: {f.title}",
            baseline_description=f.operational_impact,
            affected_workloads=f.affected_system,
            manual_hours_saved_monthly=hrs_saved,
            msu_saved_monthly=msu_saved,
            annual_labor_savings=annual_labor,
            annual_infra_savings=annual_infra,
            total_annual_value=total_val,
            calculation_methodology=methodology,
            value_classification=classification,
            insufficient_data=insufficient,
            missing_inputs_json=missing,
            complexity="Medium",
            time_to_realize_months=3,
            is_simulated=f.is_simulated,
        )
        db.add(bve)
        results.append(_serialize_bve(bve, currency))

    db.commit()
    return results


def _serialize_bve(bve: BusinessValueEstimate, currency: str) -> dict:
    return {
        "id": bve.id,
        "finding_id": bve.finding_id,
        "title": bve.title,
        "baseline_description": bve.baseline_description,
        "affected_workloads": bve.affected_workloads,
        "manual_hours_saved_monthly": bve.manual_hours_saved_monthly,
        "msu_saved_monthly": bve.msu_saved_monthly,
        "annual_labor_savings": bve.annual_labor_savings,
        "annual_infra_savings": bve.annual_infra_savings,
        "total_annual_value": bve.total_annual_value,
        "display_value": "Insufficient data to calculate" if bve.insufficient_data else f"{currency} {bve.total_annual_value:,.2f}/yr",
        "calculation_methodology": bve.calculation_methodology,
        "value_classification": bve.value_classification,
        "insufficient_data": bve.insufficient_data,
        "missing_inputs": bve.missing_inputs_json,
        "complexity": bve.complexity,
        "time_to_realize_months": bve.time_to_realize_months,
        "is_simulated": bve.is_simulated,
    }
