from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.deps import require_permission, resolve_tenant_id
from app.core.database import get_db
from app.models.entities import User
from app.services.modernization_engine import STRATEGIES, assess_modernization

router = APIRouter(prefix="/modernization", tags=["Module G: Mainframe Modernization Intelligence"])


@router.get("/assessments")
def get_modernization_assessments(
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("read:modernization")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    items = assess_modernization(db, tid)
    return {"strategies": STRATEGIES, "items": items}
