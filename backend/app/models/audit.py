from typing import Optional
from sqlalchemy import String, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.database.base import Base, TimestampMixin


class AuditLog(Base, TimestampMixin):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    resource: Mapped[str] = mapped_column(String(200), nullable=False)
    time_str: Mapped[str] = mapped_column(String(50), nullable=False)
    ip: Mapped[str] = mapped_column(String(50), default="10.24.8.116", nullable=False)
    detail: Mapped[str] = mapped_column(Text, nullable=False)

    @property
    def user(self) -> str:
        return self.user_name

    @property
    def time(self) -> str:
        return self.time_str

