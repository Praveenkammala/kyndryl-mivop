from typing import Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile
from sqlalchemy.orm import Session
from app.api.deps import log_audit, require_permission, resolve_tenant_id
from app.core.config import get_settings
from app.core.database import get_db
from app.models.entities import DataImportJob, User
from app.services.ingestion_service import ingest_dataset

router = APIRouter(prefix="/ingestion", tags=["Data Ingestion & Quality"])


@router.get("/history")
def list_import_history(
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("read:dashboard")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    jobs = db.query(DataImportJob).filter(DataImportJob.tenant_id == tid).order_by(DataImportJob.created_at.desc()).all()
    return {
        "items": [
            {
                "id": j.id,
                "filename": j.filename,
                "dataset_type": j.dataset_type,
                "file_format": j.file_format,
                "total_rows": j.total_rows,
                "valid_rows": j.valid_rows,
                "duplicate_rows": j.duplicate_rows,
                "error_rows": j.error_rows,
                "quality_score": j.quality_score,
                "lineage": j.lineage_json,
                "errors": j.errors_json,
                "uploaded_by": j.uploaded_by,
                "created_at": j.created_at.isoformat(),
                "is_simulated": j.is_simulated,
            }
            for j in jobs
        ]
    }


@router.post("/upload")
async def upload_dataset(
    request: Request,
    file: UploadFile = File(...),
    dataset_type: str = Form("incidents"),
    is_simulated: bool = Form(True),
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("write:data")),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    raw = await file.read()
    if len(raw) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail=f"File exceeds {settings.MAX_UPLOAD_SIZE_MB} MB limit")

    tid = resolve_tenant_id(current_user, tenant_id)
    job = ingest_dataset(db, tid, file.filename or "upload.csv", dataset_type, raw, current_user.email, is_simulated=is_simulated)
    log_audit(db, tid, current_user, "INGEST_DATASET", "data_import_job", job.id, {"filename": job.filename, "quality_score": job.quality_score}, request)
    return {
        "id": job.id,
        "filename": job.filename,
        "total_rows": job.total_rows,
        "valid_rows": job.valid_rows,
        "duplicate_rows": job.duplicate_rows,
        "error_rows": job.error_rows,
        "quality_score": job.quality_score,
        "errors": job.errors_json,
    }
