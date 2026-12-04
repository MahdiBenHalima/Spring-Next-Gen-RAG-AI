from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
import os

from app.core.config import settings

router = APIRouter(
    prefix="/api/v1/files",
    tags=["Files"]
)


@router.get("/{year}/{month}/{filename}")
def download_file(
    year: int,
    month: int,
    filename: str
):

    if filename != os.path.basename(filename) or not filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=404, detail='PDF not found')
    file_path = os.path.join(
        settings.STORAGE_DIR,
        "outputs",
        str(year),
        f"{month:02d}",
        filename
    )

    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=404,
            detail="PDF not found"
        )

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=filename
    )