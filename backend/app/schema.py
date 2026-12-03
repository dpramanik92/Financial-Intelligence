from uuid import UUID
from datetime import datetime,date
from pydantic import BaseModel, ConfigDict, Field


class CompanyCreate(BaseModel):
    company_name: str = Field(min_length=1, max_length=255)
    industry: str | None = Field(default=None, max_length=100)
    cin: str | None = Field(default=None, max_length=21)    


class CompanyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_name: str
    industry: str | None
    cin: str | None
    created_at: datetime | None
    updated_at: datetime    


class AnnualReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    financial_year: str
    reporting_period_end: date
    file_name: str
    file_path: str
    file_hash: str | None
    document_version: str
    processing_status: str
    uploaded_at: datetime
