from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, log_audit, require_permission, resolve_tenant_id
from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import ROLE_PERMISSIONS, get_password_hash
from app.models.entities import AuditEvent, Tenant, User
from app.schemas.auth import TenantOut, UserCreate, UserOut

router = APIRouter(prefix="/admin", tags=["Administration"])


@router.get("/tenants", response_model=list[TenantOut])
def list_tenants(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.role == "platform_admin":
        tenants = db.query(Tenant).order_by(Tenant.name).all()
    else:
        tenants = db.query(Tenant).filter(Tenant.id == current_user.tenant_id).all()
    return [
        TenantOut(
            id=t.id,
            name=t.name,
            slug=t.slug,
            industry=t.industry,
            is_simulated=t.is_simulated,
            is_active=t.is_active,
        )
        for t in tenants
    ]


@router.get("/users", response_model=list[UserOut])
def list_users(
    tenant_id: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("*")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    users = db.query(User).filter(User.tenant_id == tid).all()
    return [
        UserOut(
            id=u.id,
            tenant_id=u.tenant_id,
            email=u.email,
            full_name=u.full_name,
            role=u.role,
            is_active=u.is_active,
            permissions=sorted(ROLE_PERMISSIONS.get(u.role, set())),
        )
        for u in users
    ]


@router.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(
    request: Request,
    body: UserCreate,
    current_user: User = Depends(require_permission("*")),
    db: Session = Depends(get_db),
):
    if body.role not in ROLE_PERMISSIONS:
        raise HTTPException(status_code=400, detail=f"Unknown role: {body.role}")
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(status_code=409, detail="Email already registered")
    tid = resolve_tenant_id(current_user, body.tenant_id)
    user = User(
        tenant_id=tid,
        email=body.email,
        full_name=body.full_name,
        hashed_password=get_password_hash(body.password),
        role=body.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    log_audit(db, tid, current_user, "CREATE_USER", "user", user.id, {"role": user.role}, request)
    return UserOut(
        id=user.id,
        tenant_id=user.tenant_id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
        permissions=sorted(ROLE_PERMISSIONS.get(user.role, set())),
    )


@router.get("/audit-events")
def list_audit_events(
    tenant_id: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(require_permission("read:dashboard")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    events = (
        db.query(AuditEvent)
        .filter(AuditEvent.tenant_id == tid)
        .order_by(AuditEvent.created_at.desc())
        .limit(limit)
        .all()
    )
    return {
        "items": [
            {
                "id": e.id,
                "user_email": e.user_email,
                "action": e.action,
                "resource_type": e.resource_type,
                "resource_id": e.resource_id,
                "details": e.details_json,
                "ip_address": e.ip_address,
                "created_at": e.created_at.isoformat(),
            }
            for e in events
        ]
    }


@router.get("/ai-config")
def get_ai_config(current_user: User = Depends(get_current_user)):
    settings = get_settings()
    return {
        "ai_provider": settings.AI_PROVIDER,
        "demo_mode": settings.AI_PROVIDER == "demo" or (
            settings.AI_PROVIDER == "openai" and not settings.OPENAI_API_KEY
        ),
        "openai_configured": bool(settings.OPENAI_API_KEY),
        "openai_model": settings.OPENAI_MODEL,
        "ollama_base_url": settings.OLLAMA_BASE_URL,
        "ollama_model": settings.OLLAMA_MODEL,
        "notice": "No external LLM credentials configured; running in deterministic + statistical Demo Mode."
        if settings.AI_PROVIDER == "demo" or not settings.OPENAI_API_KEY
        else f"Configured for {settings.AI_PROVIDER}",
    }
