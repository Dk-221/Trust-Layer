from typing import Optional, List
from sqlalchemy import String, Integer, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin


class ScreeningRecord(Base, TimestampMixin):
    __tablename__ = "screening_records"

    id: Mapped[str] = mapped_column(String(50), primary_key=True, index=True)  # e.g. "SCR-90812"
    customer_id: Mapped[Optional[str]] = mapped_column(String(50), ForeignKey("customers.id"), nullable=True, index=True)
    subject: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True)  # 'PEP' | 'Sanctions' | 'Adverse Media' | 'Watchlist'
    matched_entity: Mapped[str] = mapped_column(String(150), nullable=False)
    source: Mapped[str] = mapped_column(String(150), nullable=False)
    confidence: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="Needs review", nullable=False)  # 'Needs review' | 'Cleared' | 'Escalated' | 'Confirmed'
    risk: Mapped[str] = mapped_column(String(20), default="Low", nullable=False)  # 'Low' | 'Medium' | 'High' | 'Critical'
    date_str: Mapped[str] = mapped_column(String(50), default="Today, 09:40", nullable=False)
    explanation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    name_match_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    dob_match: Mapped[str] = mapped_column(String(50), default="Unverified", nullable=False)
    nationality_match: Mapped[str] = mapped_column(String(50), default="Needs review", nullable=False)
    source_reliability: Mapped[str] = mapped_column(String(50), default="High", nullable=False)

    # Relationships
    customer: Mapped[Optional["Customer"]] = relationship("Customer", back_populates="screening_records")
    notes: Mapped[List["ScreeningNote"]] = relationship("ScreeningNote", back_populates="screening", cascade="all, delete-orphan")

    @property
    def date(self) -> str:
        return self.date_str or "Today"

    @property
    def matchedEntity(self) -> str:
        return self.matched_entity


class ScreeningNote(Base, TimestampMixin):
    __tablename__ = "screening_notes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    screening_record_id: Mapped[str] = mapped_column(String(50), ForeignKey("screening_records.id"), nullable=False, index=True)
    author_name: Mapped[str] = mapped_column(String(100), default="Compliance Analyst", nullable=False)
    note: Mapped[str] = mapped_column(Text, nullable=False)

    screening: Mapped["ScreeningRecord"] = relationship("ScreeningRecord", back_populates="notes")
