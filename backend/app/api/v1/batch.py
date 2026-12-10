from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.deps import require_permission, resolve_tenant_id
from app.core.database import get_db
from app.models.entities import User
from app.services.batch_analyzer import analyze_batch_workloads

router = APIRouter(prefix="/batch", tags=["Module C: Mainframe Batch Workload Intelligence"])


@router.get("/analysis")
def get_batch_analysis(
    tenant_id: Optional[str] = Query(None),
    environment_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("read:batch")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    return analyze_batch_workloads(db, tid, environment_id=environment_id)
