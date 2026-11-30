from typing import Optional, List
from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin


class Customer(Base, TimestampMixin):
    __tablename__ = "customers"

    id: Mapped[str] = mapped_column(String(50), primary_key=True, index=True)  # e.g. "CUS-28491"
    name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    date_of_birth: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    country: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    type: Mapped[str] = mapped_column(String(20), nullable=False, default="Individual")  # 'Individual' | 'Business'
    company: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    risk: Mapped[str] = mapped_column(String(20), default="Low", nullable=False)  # 'Low' | 'Medium' | 'High' | 'Critical'
    score: Mapped[int] = mapped_column(Integer, default=15, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="Pending", nullable=False)  # 'Verified' | 'In review' | 'Pending' | 'Rejected'
    initials: Mapped[str] = mapped_column(String(10), default="CU", nullable=False)
    created: Mapped[Optional[str]] = mapped_column(String(50), default="Today", nullable=True)
    created_str: Mapped[Optional[str]] = mapped_column(String(50), default="Today", nullable=True)

    # Relationships
    documents: Mapped[List["CustomerDocument"]] = relationship("CustomerDocument", back_populates="customer", cascade="all, delete-orphan")
    risk_assessments: Mapped[List["RiskAssessment"]] = relationship("RiskAssessment", back_populates="customer", cascade="all, delete-orphan")
    screening_records: Mapped[List["ScreeningRecord"]] = relationship("ScreeningRecord", back_populates="customer")

    def __init__(self, **kwargs):
        if "created_str" in kwargs and "created" not in kwargs:
            kwargs["created"] = kwargs["created_str"]
        elif "created" in kwargs and "created_str" not in kwargs:
            kwargs["created_str"] = kwargs["created"]
        super().__init__(**kwargs)


class CustomerDocument(Base, TimestampMixin):
    __tablename__ = "customer_documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[str] = mapped_column(String(50), ForeignKey("customers.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    doc_type: Mapped[str] = mapped_column(String(100), default="Identity document", nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="Verified", nullable=False)
    detail: Mapped[str] = mapped_column(String(255), default="Verified", nullable=False)
    file_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    customer: Mapped["Customer"] = relationship("Customer", back_populates="documents")
