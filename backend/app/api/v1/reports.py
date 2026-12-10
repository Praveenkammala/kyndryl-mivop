from typing import Optional
from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session
from app.api.deps import require_permission, resolve_tenant_id
from app.core.database import get_db
from app.models.entities import User
from app.services.report_service import build_report_payload, export_report_csv, export_report_pdf

router = APIRouter(prefix="/reports", tags=["Module I: Customer Value Report Generator"])


@router.get("/preview")
def preview_customer_report(
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("read:reports")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    return build_report_payload(db, tid)


@router.get("/export/csv")
def download_report_csv(
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("export:reports")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    payload = build_report_payload(db, tid)
    csv_bytes = export_report_csv(payload)
    return Response(
        content=csv_bytes,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=mivop_customer_value_report.csv"},
    )


@router.get("/export/pdf")
def download_report_pdf(
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("export:reports")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    payload = build_report_payload(db, tid)
    pdf_bytes = export_report_pdf(payload)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=mivop_customer_value_report.pdf"},
    )
