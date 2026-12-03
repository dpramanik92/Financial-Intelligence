CREATE TABLE annual_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_id UUID NOT NULL REFERENCES companies(id) ON DELETE RESTRICT,
    financial_year VARCHAR(9) NOT NULL,
    reporting_period_end DATE NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    file_path TEXT NOT NULL,
    file_hash VARCHAR(64),
    document_version VARCHAR(30) NOT NULL DEFAULT 'original',
    processing_status VARCHAR(30) NOT NULL DEFAULT 'uploaded',
    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);