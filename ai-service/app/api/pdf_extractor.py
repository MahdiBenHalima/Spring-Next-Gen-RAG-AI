from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException
)

from app.common.pdf_extractor import (
    extract_text_from_pdf
)

router = APIRouter(
    prefix="/api/v1/pdf",
    tags=["PDF"]
)


@router.post("/extract-text")
async def extract_pdf_text(
    file: UploadFile = File(...)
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

    tender = extract_text_from_pdf(
        str(pdf_path)
    )

    return {
        "tender": tender
    }