from typing import Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.api.deps import log_audit, require_permission, resolve_tenant_id
from app.core.config import get_settings
from app.core.database import get_db
from app.models.entities import KnowledgeDocument, User
from app.services.rag_service import ingest_knowledge_document, query_knowledge_base

router = APIRouter(prefix="/knowledge", tags=["Module H: AI Knowledge & Research Assistant"])


class RAGQuery(BaseModel):
    question: str
    domain_filter: Optional[str] = None
    top_k: int = 4


@router.get("/documents")
def list_knowledge_documents(
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("read:knowledge")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    docs = db.query(KnowledgeDocument).filter(KnowledgeDocument.tenant_id == tid).order_by(KnowledgeDocument.uploaded_at.desc()).all()
    return {
        "items": [
            {
                "id": d.id,
                "filename": d.filename,
                "doc_type": d.doc_type,
                "domain_tag": d.domain_tag,
                "char_count": d.char_count,
                "chunk_count": d.chunk_count,
                "uploaded_by": d.uploaded_by,
                "uploaded_at": d.uploaded_at.isoformat(),
                "is_simulated": d.is_simulated,
            }
            for d in docs
        ]
    }


@router.post("/documents")
async def upload_knowledge_document(
    request: Request,
    file: UploadFile = File(...),
    domain_tag: str = Form("z/OS"),
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("query:knowledge")),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    raw = await file.read()
    if len(raw) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail=f"File exceeds {settings.MAX_UPLOAD_SIZE_MB} MB limit")
    allowed = {"pdf", "txt", "md", "docx", "csv"}
    ext = (file.filename or "").rsplit(".", 1)[-1].lower()
    if ext not in allowed:
        raise HTTPException(status_code=400, detail=f"Unsupported file type '.{ext}'. Allowed: {sorted(allowed)}")

    tid = resolve_tenant_id(current_user, tenant_id)
    doc = ingest_knowledge_document(db, tid, file.filename or "document.txt", raw, domain_tag, current_user.email, is_simulated=False)
    log_audit(db, tid, current_user, "UPLOAD_KNOWLEDGE_DOC", "knowledge_document", doc.id, {"filename": doc.filename}, request)
    return {"id": doc.id, "filename": doc.filename, "chunk_count": doc.chunk_count}


@router.post("/query")
def ask_knowledge_assistant(
    body: RAGQuery,
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("query:knowledge")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    return query_knowledge_base(db, tid, body.question, top_k=body.top_k, domain_filter=body.domain_filter)
