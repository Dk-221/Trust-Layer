from typing import Optional, List
from sqlalchemy import String, Integer, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin


class RiskAssessment(Base, TimestampMixin):
    __tablename__ = "risk_assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[str] = mapped_column(String(50), ForeignKey("customers.id"), nullable=False, index=True)
    risk_score: Mapped[int] = mapped_column(Integer, default=15, nullable=False)
    risk_level: Mapped[str] = mapped_column(String(20), default="Low", nullable=False)  # 'Low' | 'Medium' | 'High' | 'Critical'
    explanation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    customer: Mapped["Customer"] = relationship("Customer", back_populates="risk_assessments")
    factors: Mapped[List["RiskFactor"]] = relationship("RiskFactor", back_populates="assessment", cascade="all, delete-orphan")


class RiskFactor(Base, TimestampMixin):
    __tablename__ = "risk_factors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    risk_assessment_id: Mapped[int] = mapped_column(Integer, ForeignKey("risk_assessments.id"), nullable=False, index=True)
    label: Mapped[str] = mapped_column(String(100), nullable=False)  # 'Geographic exposure', 'Identity & verification', 'Screening results', 'Transaction behavior'
    score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    weight: Mapped[int] = mapped_column(Integer, default=25, nullable=False)
    detail: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    assessment: Mapped["RiskAssessment"] = relationship("RiskAssessment", back_populates="factors")
