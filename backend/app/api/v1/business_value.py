from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.api.deps import log_audit, require_permission, resolve_tenant_id
from app.core.database import get_db
from app.models.entities import CostAssumption, User
from app.services.prioritization_engine import DEFAULT_WEIGHTS, prioritize_opportunities
from app.services.value_engine import calculate_business_value

router = APIRouter(prefix="/value", tags=["Modules F & J: Business Value & Prioritization"])


class CostAssumptionUpdate(BaseModel):
    labor_rate_hourly: Optional[float] = None
    msu_monthly_cost: Optional[float] = None
    dasd_tb_monthly_cost: Optional[float] = None
    downtime_hourly_cost: Optional[float] = None
    currency: str = "USD"


class PriorityWeightsIn(BaseModel):
    business_impact: float = 0.25
    operational_impact: float = 0.20
    cost_savings: float = 0.20
    risk_reduction: float = 0.15
    feasibility: float = 0.10
    effort_inverse: float = 0.10


@router.get("/assumptions")
def get_cost_assumptions(
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("read:value")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    ca = db.query(CostAssumption).filter(CostAssumption.tenant_id == tid).first()
    if not ca:
        return {"labor_rate_hourly": None, "msu_monthly_cost": None, "dasd_tb_monthly_cost": None, "downtime_hourly_cost": None, "currency": "USD"}
    return {
        "labor_rate_hourly": ca.labor_rate_hourly,
        "msu_monthly_cost": ca.msu_monthly_cost,
        "dasd_tb_monthly_cost": ca.dasd_tb_monthly_cost,
        "downtime_hourly_cost": ca.downtime_hourly_cost,
        "currency": ca.currency,
        "is_simulated": ca.is_simulated,
    }


@router.put("/assumptions")
def update_cost_assumptions(
    body: CostAssumptionUpdate,
    request: Request,
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("write:value_assumptions")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    ca = db.query(CostAssumption).filter(CostAssumption.tenant_id == tid).first()
    if not ca:
        ca = CostAssumption(tenant_id=tid, is_simulated=False)
        db.add(ca)
    ca.labor_rate_hourly = body.labor_rate_hourly
    ca.msu_monthly_cost = body.msu_monthly_cost
    ca.dasd_tb_monthly_cost = body.dasd_tb_monthly_cost
    ca.downtime_hourly_cost = body.downtime_hourly_cost
    ca.currency = body.currency
    ca.updated_at = datetime.now(timezone.utc)
    db.commit()
    values = calculate_business_value(db, tid)
    log_audit(db, tid, current_user, "UPDATE_COST_ASSUMPTIONS", "cost_assumption", ca.id, body.model_dump(), request)
    return {"assumptions": body.model_dump(), "opportunities": values}


@router.get("/opportunities")
def get_value_opportunities(
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("read:value")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    items = calculate_business_value(db, tid)
    total_annual = sum(i["total_annual_value"] or 0.0 for i in items if not i["insufficient_data"])
    total_hrs = sum(i["manual_hours_saved_monthly"] for i in items)
    return {
        "items": items,
        "summary": {
            "total_opportunities": len(items),
            "total_annual_value": round(total_annual, 2),
            "total_monthly_hours_saved": round(total_hrs, 1),
            "insufficient_data_count": sum(1 for i in items if i["insufficient_data"]),
        },
    }


@router.get("/prioritization")
def get_prioritization(
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("read:value")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    return {"weights": DEFAULT_WEIGHTS, "items": prioritize_opportunities(db, tid)}


@router.post("/prioritization/simulate")
def simulate_prioritization(
    body: PriorityWeightsIn,
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("read:value")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    w = body.model_dump()
    return {"weights": w, "items": prioritize_opportunities(db, tid, weights=w)}
