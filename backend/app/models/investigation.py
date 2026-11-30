from typing import Optional, List
from sqlalchemy import String, Integer, ForeignKey, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin


class Investigation(Base, TimestampMixin):
    __tablename__ = "investigations"

    id: Mapped[str] = mapped_column(String(50), primary_key=True, index=True)  # e.g. "INV-2026-0184"
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    customer_id: Mapped[Optional[str]] = mapped_column(String(50), ForeignKey("customers.id"), nullable=True, index=True)
    customer_name: Mapped[str] = mapped_column(String(150), nullable=False)
    customer_ref: Mapped[str] = mapped_column(String(50), nullable=False)
    analyst_name: Mapped[str] = mapped_column(String(100), default="Sarah Mitchell", nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="In progress", nullable=False)  # 'Open' | 'In progress' | 'Submitted for review' | 'Closed'
    priority: Mapped[str] = mapped_column(String(20), default="Urgent", nullable=False)  # 'Low' | 'Medium' | 'High' | 'Urgent'
    alert_trigger: Mapped[str] = mapped_column(String(200), default="High-confidence PEP match on onboarding screening", nullable=False)
    match_confidence: Mapped[int] = mapped_column(Integer, default=96, nullable=False)
    transaction_volume: Mapped[str] = mapped_column(String(100), default="$184,200 (30d)", nullable=False)
    signal_callout: Mapped[str] = mapped_column(Text, default="Signal requires human disposition before customer profile can be approved.", nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    timeline: Mapped[List["InvestigationTimeline"]] = relationship("InvestigationTimeline", back_populates="investigation", cascade="all, delete-orphan")
    evidence: Mapped[List["InvestigationEvidence"]] = relationship("InvestigationEvidence", back_populates="investigation", cascade="all, delete-orphan")


class InvestigationTimeline(Base, TimestampMixin):
    __tablename__ = "investigation_timelines"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    investigation_id: Mapped[str] = mapped_column(String(50), ForeignKey("investigations.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    detail: Mapped[str] = mapped_column(Text, nullable=False)
    event_time: Mapped[str] = mapped_column(String(50), nullable=False)
    tone: Mapped[str] = mapped_column(String(20), default="mint", nullable=False)  # 'mint' | 'blue' | 'amber' | 'rose' | 'slate'
    is_last: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    investigation: Mapped["Investigation"] = relationship("Investigation", back_populates="timeline")


class InvestigationEvidence(Base, TimestampMixin):
    __tablename__ = "investigation_evidence"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    investigation_id: Mapped[str] = mapped_column(String(50), ForeignKey("investigations.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    detail: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(50), default="PDF", nullable=False)
    file_size: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    investigation: Mapped["Investigation"] = relationship("Investigation", back_populates="evidence")
