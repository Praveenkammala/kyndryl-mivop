from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.deps import require_permission, resolve_tenant_id
from app.core.database import get_db
from app.models.entities import User
from app.services.impact_service import get_impact_summary

router = APIRouter(prefix="/impact", tags=["Business Impact Measurement"])


@router.get("/summary")
def read_impact_summary(
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("read:dashboard")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    return get_impact_summary(db, tid)
