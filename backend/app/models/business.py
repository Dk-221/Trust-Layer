from typing import Optional
from sqlalchemy import String, Integer, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin


class BusinessEntity(Base, TimestampMixin):
    __tablename__ = "business_entities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[Optional[str]] = mapped_column(String(50), ForeignKey("customers.id"), nullable=True, unique=True)
    company_name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    registration_number: Mapped[str] = mapped_column(String(100), nullable=False)
    jurisdiction: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(100), default="Corporation", nullable=False)
    tax_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    stage: Mapped[str] = mapped_column(String(100), default="Document review", nullable=False)
    stage_detail: Mapped[str] = mapped_column(String(255), default="2 of 4 steps completed", nullable=False)
    ubo_info: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON or text description of UBOs
    status: Mapped[str] = mapped_column(String(50), default="Pending", nullable=False)


class VerificationRecord(Base, TimestampMixin):
    __tablename__ = "verification_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[str] = mapped_column(String(50), ForeignKey("customers.id"), nullable=False, index=True)
    business_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("business_entities.id"), nullable=True)
    verification_type: Mapped[str] = mapped_column(String(20), default="KYC", nullable=False)  # 'KYC' | 'KYB'
    stage: Mapped[str] = mapped_column(String(100), default="Document review", nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="Pending", nullable=False)
    checks_completed: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    checks_total: Mapped[int] = mapped_column(Integer, default=4, nullable=False)
    review_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reviewer_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
