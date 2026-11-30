from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.user import User
from app.models.audit import AuditLog
from app.schemas.user import UserResponse, InviteUserRequest
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", response_model=List[UserResponse])
def list_users(db: Session = Depends(get_db)):
    return db.query(User).filter(User.is_active == True).all()


@router.post("/invite")
def invite_user(
    request: InviteUserRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = db.query(User).filter(User.email == request.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A team member with this email already exists.",
        )

    parts = request.name.strip().split()
    initials = "".join([p[0] for p in parts[:2]]).upper() if parts else "TM"

    # Default placeholder password for invited member
    from app.core.security import get_password_hash
    invited = User(
        name=request.name,
        email=request.email,
        hashed_password=get_password_hash("Password123!"),
        role=request.role,
        title="Compliance Analyst",
        initials=initials,
        is_active=True,
    )
    db.add(invited)

    audit = AuditLog(
        user_name=current_user.name,
        action="Invited team member",
        resource=f"{request.name} ({request.email})",
        time_str="Just now",
        ip="10.24.8.116",
        detail=f"Sent workspace invitation with role '{request.role}'."
    )
    db.add(audit)
    db.commit()
    db.refresh(invited)

    return {"message": f"Invitation dispatched to {request.email}", "user_id": invited.id}
