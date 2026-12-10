from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.deps import require_permission, resolve_tenant_id
from app.core.database import get_db
from app.models.entities import User
from app.services.incident_correlator import analyze_incidents

router = APIRouter(prefix="/incidents", tags=["Module D: Intelligent Incident & Problem Management"])


@router.get("/analysis")
def get_incident_analysis(
    tenant_id: Optional[str] = Query(None),
    subsystem: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("read:incidents")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    return analyze_incidents(db, tid, subsystem=subsystem, severity=severity)
