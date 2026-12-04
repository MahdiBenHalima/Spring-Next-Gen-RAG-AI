import os
import shutil
import uuid
from datetime import datetime

from fastapi import UploadFile, HTTPException

from app.core.config import settings


ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".pptx"
}


def save_uploaded_file(
    file: UploadFile
) -> tuple[str, str]:

    today = datetime.now()

    input_dir = os.path.join(
        settings.STORAGE_DIR,
        "inputs",
        str(today.year),
        f"{today.month:02d}"
    )

    os.makedirs(
        input_dir,
        exist_ok=True
    )

    extension = os.path.splitext(
        file.filename
    )[1].lower()

    if extension not in ALLOWED_EXTENSIONS:

        raise HTTPException(
            status_code=400,
            detail=(
                "Format non supporté. "
                "Formats acceptés : PDF, DOCX, PPTX."
            )
        )

    safe_filename = (
        f"{uuid.uuid4().hex[:8]}_"
        f"{os.path.basename(file.filename or 'document')}"
    )

    file_path = os.path.join(
        input_dir,
        safe_filename
    )

    with open(
        file_path,
        "wb"
    ) as buffer:

        shutil.copyfileobj(
            file.file,
            buffer
        )

    return file_path, extension