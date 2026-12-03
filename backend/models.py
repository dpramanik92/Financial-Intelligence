from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    DateTime,
    String,
    UniqueConstraint,
    func,
    ForeignKey,
    Text,
    Date,
)

from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from backend.database import Base

class Company(Base):
    __tablename__ = "companies"

    __table_args__ = (
        UniqueConstraint("cin", name="companies_cin_unique"),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
    )

    company_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,

    )

    industry: Mapped[str] = mapped_column(
        String(100),
        nullable=True,
    )

    created_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=False),
        server_default=func.now(),
        nullable=True,
    )

    cin: Mapped[str] = mapped_column(
        String(21),
        nullable=True,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class AnnualReport(Base):
    __tablename__ = "annual_reports"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=func.gen_random_uuid(),
    )

    company_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="RESTRICT"),
        nullable=False,
    )

    financial_year: Mapped[str] = mapped_column(
        String(9),
        nullable=False,
    )

    reporting_period_end: Mapped[Date] = mapped_column(
        Date,
        nullable=False,
    )

    file_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    file_path: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    file_hash: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
    )

    document_version: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default="original",
    )

    processing_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        server_default="uploaded",
    )

    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
