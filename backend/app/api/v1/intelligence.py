from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.api.deps import log_audit, require_permission, resolve_tenant_id
from app.core.database import get_db
from app.models.entities import Finding, User
from app.services.intelligence_engine import run_full_intelligence

router = APIRouter(prefix="/intelligence", tags=["Module B: AI Operational Intelligence"])


class ReviewDecision(BaseModel):
    decision: str  # Approved | Rejected


@router.post("/analyze")
def trigger_analysis(
    request: Request,
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("run:analysis")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    res = run_full_intelligence(db, tid)
    log_audit(db, tid, current_user, "RUN_INTELLIGENCE", "analysis_run", res["analysis_run_id"], res, request)
    return res


@router.get("/findings")
def list_findings(
    tenant_id: Optional[str] = Query(None),
    module: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("read:dashboard")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    q = db.query(Finding).filter(Finding.tenant_id == tid)
    if module:
        q = q.filter(Finding.module == module)
    findings = q.order_by(Finding.confidence_score.desc()).all()
    return {
        "items": [
            {
                "id": f.id,
                "module": f.module,
                "title": f.title,
                "description": f.description,
                "evidence": [e for e in (f.evidence_json or []) if isinstance(e, str)],
                "affected_system": f.affected_system,
                "probable_root_cause": f.probable_root_cause,
                "operational_impact": f.operational_impact,
                "business_impact": f.business_impact,
                "confidence_score": f.confidence_score,
                "confidence_level": f.confidence_level,
                "recommended_action": f.recommended_action,
                "required_human_validation": f.required_human_validation,
                "fact_type": f.fact_type,
                "review_status": f.review_status,
                "reviewed_by": f.reviewed_by,
                "is_simulated": f.is_simulated,
            }
            for f in findings
        ]
    }


@router.post("/findings/{finding_id}/review")
def review_finding(
    finding_id: str,
    body: ReviewDecision,
    request: Request,
    current_user: User = Depends(require_permission("review:findings")),
    db: Session = Depends(get_db),
):
    if body.decision not in {"Approved", "Rejected"}:
        raise HTTPException(status_code=400, detail="Decision must be 'Approved' or 'Rejected'")
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    resolve_tenant_id(current_user, finding.tenant_id)
    finding.review_status = body.decision
    finding.reviewed_by = current_user.email
    finding.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    log_audit(db, finding.tenant_id, current_user, f"REVIEW_FINDING_{body.decision.upper()}", "finding", finding.id, {}, request)
    return {"id": finding.id, "review_status": finding.review_status, "reviewed_by": finding.reviewed_by}
