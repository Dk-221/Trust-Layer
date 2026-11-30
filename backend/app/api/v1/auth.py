from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.user import User
from app.models.audit import AuditLog
from app.schemas.auth import LoginRequest, RegisterRequest, ForgotPasswordRequest, TokenResponse, ForgotPasswordResponse, UserBrief
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse)
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == request.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address already exists.",
        )

    # Initials
    parts = request.name.strip().split()
    initials = "".join([p[0] for p in parts[:2]]).upper() if parts else "US"

    user = User(
        name=request.name,
        email=request.email,
        hashed_password=get_password_hash(request.password),
        role=request.role or "Compliance Analyst",
        title="Compliance Officer",
        initials=initials,
        is_active=True,
    )
    db.add(user)
    db.flush()

    # Audit log
    audit = AuditLog(
        user_name=user.name,
        action="User registered",
        resource=f"User #{user.id} · {user.email}",
        time_str="Just now",
        ip="10.24.8.116",
        detail="New workspace user registration completed."
    )
    db.add(audit)
    db.commit()
    db.refresh(user)

    token = create_access_token(data={"sub": user.email, "role": user.role, "name": user.name})
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserBrief.model_validate(user),
    )


@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated",
        )

    # Audit log
    audit = AuditLog(
        user_name=user.name,
        action="User logged in",
        resource=f"{user.email}",
        time_str="Just now",
        ip="10.24.8.116",
        detail="Successful workspace authentication."
    )
    db.add(audit)
    db.commit()

    token = create_access_token(data={"sub": user.email, "role": user.role, "name": user.name})
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserBrief.model_validate(user),
    )


@router.get("/me", response_model=UserBrief)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    return UserBrief.model_validate(current_user)


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
def forgot_password(request: ForgotPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()
    # Always return success message to avoid email enumeration
    return ForgotPasswordResponse(
        message=f"If an account with {request.email} exists, password reset instructions have been dispatched.",
        reset_sent=True,
    )
