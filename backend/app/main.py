from fastapi import FastAPI, Depends, HTTPException
from fastapi import UploadFile, File, Form
from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from uuid import uuid4, UUID
from pypdf import PdfReader


from backend.database import get_db
from backend.models import Company, AnnualReport
from backend.app.schema import CompanyResponse, CompanyCreate, AnnualReportResponse

app = FastAPI(
    title = "Financial Intelligence API",
    description="Backend API for annual report intelligence",
    version="0.1.0",

)

@app.get("/")
def root():
    return {
        "message": "Financial Intelligence API is running"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/companies")
def get_companies(db: Session = Depends(get_db)):
    companies = db.query(Company).all()
    return companies


@app.post("/companies",response_model=CompanyResponse, status_code=201)
def create_company(company: CompanyCreate, db: Session = Depends(get_db),):
    company = Company(
        id = uuid4(),
        company_name = company.company_name,
        industry = company.industry,
        cin = company.cin,
    )

    try:
        db.add(company)
        db.commit()
        db.refresh(company)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409, 
            detail="Company with this CIN already exists."
        )

    return company

@app.post("/upload", response_model=AnnualReportResponse, status_code=201)
async def upload_report(file: UploadFile = File(...),
                        company_id: UUID = Form(...),
                        financial_year: str = Form(...),
                        reporting_period_end: date = Form(...),
                        db: Session = Depends(get_db)
):
    company = db.query(Company).filter(Company.id == company_id).first()

    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Invalid file content type"
        )
    
    content = await file.read(1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )
    
    await file.seek(0)

    from pathlib import Path

    STORAGE_DIR = Path("storage/annual_reports")

    STORAGE_DIR.mkdir(parents=True, exist_ok=True)

    CHUNK_SIZE = 1024 * 1024 # 1 MB
    MAX_FILE_SIZE = 50 * 1024 * 1024 # 50 MB

    report_id = uuid4()
    company_dir = STORAGE_DIR / str(company_id)
    company_dir.mkdir(parents=True, exist_ok=True)

    temp_path = company_dir / f"{report_id}.pdf.tmp"
    final_path = company_dir / f"{report_id}.pdf"

    total_size = 0
    try:
        with open(temp_path, "wb") as f:
            while chunk := await file.read(CHUNK_SIZE):
                total_size += len(chunk)
                if total_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="Uploaded file exceeds the maximum allowed size of 50 MB"
                    )
                f.write(chunk)
    except HTTPException:
        if temp_path.exists():
            temp_path.unlink()
        raise
    finally:
        await file.close()
    
    temp_path.rename(final_path)

    try:
        reader = PdfReader(str(final_path))
        if reader.is_encrypted:
            raise HTTPException(
                status_code=400,
                detail="Password-protected PDFs are not supported"
            )
        if len(reader.pages) == 0:
            raise HTTPException(
                status_code=400,
                detail="PDF contains no pages"
            )

    except HTTPException:
        final_path.unlink()
        raise

    except Exception:
        final_path.unlink()
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is not a valid readable PDF"
        )
    
    report = AnnualReport(
        company_id=company_id,
        financial_year=financial_year,
        reporting_period_end=reporting_period_end,
        file_name=file.filename,
        file_path=str(final_path),
    )

    try:
        db.add(report)
        db.commit()
        db.refresh(report)

    except SQLAlchemyError:
        db.rollback()

        if final_path.exists():
            final_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Could not register annual report"
        )
    
    return report


