from typing import Optional, List
from sqlalchemy import String, Integer, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin


class Case(Base, TimestampMixin):
    __tablename__ = "cases"

    id: Mapped[str] = mapped_column(String(50), primary_key=True, index=True)  # e.g. "CASE-1042"
    customer_id: Mapped[Optional[str]] = mapped_column(String(50), ForeignKey("customers.id"), nullable=True, index=True)
    customer_name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    risk: Mapped[str] = mapped_column(String(20), default="High", nullable=False)  # 'Low' | 'Medium' | 'High' | 'Critical'
    analyst_name: Mapped[str] = mapped_column(String(100), default="Sarah Mitchell", nullable=False)
    priority: Mapped[str] = mapped_column(String(20), default="Urgent", nullable=False)  # 'Low' | 'Medium' | 'High' | 'Urgent'
    status: Mapped[str] = mapped_column(String(50), default="Open", nullable=False)  # 'Open' | 'In progress' | 'Pending review' | 'Resolved'
    created_str: Mapped[str] = mapped_column(String(50), default="Today, 09:42", nullable=False)
    resolution_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    notes: Mapped[List["CaseNote"]] = relationship("CaseNote", back_populates="case", cascade="all, delete-orphan")
    transactions: Mapped[List["CaseTransaction"]] = relationship("CaseTransaction", back_populates="case", cascade="all, delete-orphan")

    @property
    def created(self) -> str:
        return self.created_str or "Today"

    @property
    def customer(self) -> str:
        return self.customer_name

    @property
    def analyst(self) -> str:
        return self.analyst_name


class CaseNote(Base, TimestampMixin):
    __tablename__ = "case_notes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    case_id: Mapped[str] = mapped_column(String(50), ForeignKey("cases.id"), nullable=False, index=True)
    author_name: Mapped[str] = mapped_column(String(100), default="Compliance Analyst", nullable=False)
    note: Mapped[str] = mapped_column(Text, nullable=False)

    case: Mapped["Case"] = relationship("Case", back_populates="notes")


class CaseTransaction(Base, TimestampMixin):
    __tablename__ = "case_transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    case_id: Mapped[str] = mapped_column(String(50), ForeignKey("cases.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    detail: Mapped[str] = mapped_column(String(255), nullable=False)
    risk_level: Mapped[str] = mapped_column(String(20), default="High", nullable=False)
    amount_str: Mapped[str] = mapped_column(String(50), default="$0.00", nullable=False)
    timestamp_str: Mapped[str] = mapped_column(String(50), default="Today", nullable=False)

    case: Mapped["Case"] = relationship("Case", back_populates="transactions")
