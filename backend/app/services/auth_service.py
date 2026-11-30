from typing import Optional
from sqlalchemy.orm import Session
from app.models.user import User
from app.core.security import verify_password, get_password_hash, create_access_token


class AuthService:
    def authenticate(self, db: Session, email: str, password: str) -> Optional[User]:
        user = db.query(User).filter(User.email == email).first()
        if not user or not verify_password(password, user.hashed_password):
            return None
        return user

    def create_user(
        self,
        db: Session,
        name: str,
        email: str,
        password: str,
        role: str = "Compliance Analyst",
        title: str = "Compliance Analyst",
    ) -> User:
        parts = name.strip().split()
        initials = "".join([p[0] for p in parts[:2]]).upper() if parts else "US"
        user = User(
            name=name,
            email=email,
            hashed_password=get_password_hash(password),
            role=role,
            title=title,
            initials=initials,
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def create_token_for_user(self, user: User) -> str:
        return create_access_token(data={"sub": user.email, "role": user.role, "name": user.name})


auth_service = AuthService()
