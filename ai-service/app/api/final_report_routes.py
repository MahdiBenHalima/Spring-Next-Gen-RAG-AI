from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    HTTPException
)

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.schemas import (
    FinalReportRequest,
    FinalReportResult
)

from app.agents.final_report.service import (
    generate_final_report
)

from app.common.pdf_extractor import (
    extract_text_from_pdf
)

router = APIRouter(
    prefix="/api/v1/final-report",
    tags=["Phase 18 - Final Report"]
)


# =====================================================
# TEXT
# =====================================================

@router.post(
    "/text",
    response_model=FinalReportResult
)
def generate_report_from_text(
    request: FinalReportRequest,
    db: Session = Depends(get_db)
):

    return generate_final_report(
        request=request,
        db=db
    )


# =====================================================
# PDF
# =====================================================

@router.post(
    "/pdf",
    response_model=FinalReportResult
)
async def generate_report_from_pdf(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    if not file.filename.lower().endswith(".pdf"):

        raise HTTPException(
            status_code=400,
            detail="Le fichier doit être un PDF."
        )

    upload_dir = Path("storage/uploads")
    upload_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    pdf_path = upload_dir / f"{uuid4().hex}.pdf"

    with open(pdf_path, "wb") as buffer:
        buffer.write(await file.read())

    tender_text = extract_text_from_pdf(
        str(pdf_path)
    )

    request = FinalReportRequest(
        tender=tender_text
    )

    return generate_final_report(
        request=request,
        db=db
    )