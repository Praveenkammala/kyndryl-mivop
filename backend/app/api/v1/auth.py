from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, log_audit
from app.core.database import get_db
from app.core.rate_limit import limiter
from app.core.security import ROLE_PERMISSIONS, create_access_token, verify_password
from app.models.entities import Tenant, User
from app.schemas.auth import LoginRequest, TokenResponse, UserOut

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
@limiter.limit("30/minute")
def login(request: Request, body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled",
        )

    tenant = db.query(Tenant).filter(Tenant.id == user.tenant_id).first()
    user.last_login_at = datetime.now(timezone.utc)
    db.commit()

    token = create_access_token(subject=user.id, tenant_id=user.tenant_id, role=user.role)
    log_audit(db, user.tenant_id, user, "LOGIN", "user", user.id, {"role": user.role}, request)

    return TokenResponse(
        access_token=token,
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        tenant_id=user.tenant_id,
        tenant_name=tenant.name if tenant else "Unknown Tenant",
        permissions=sorted(ROLE_PERMISSIONS.get(user.role, set())),
    )


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return UserOut(
        id=current_user.id,
        tenant_id=current_user.tenant_id,
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role,
        is_active=current_user.is_active,
        permissions=sorted(ROLE_PERMISSIONS.get(current_user.role, set())),
    )


@router.get("/roles")
def list_roles():
    return {
        "roles": [
            {"id": role, "permissions": sorted(perms)}
            for role, perms in ROLE_PERMISSIONS.items()
        ]
    }
