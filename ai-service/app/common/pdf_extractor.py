from pathlib import Path

from pypdf import PdfReader


def extract_text_from_pdf(
    pdf_path: str
) -> str:

    path = Path(pdf_path)

    if not path.exists():

        raise FileNotFoundError(
            f"PDF introuvable : {pdf_path}"
        )

    reader = PdfReader(
        str(path)
    )

    text = ""

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:

            text += page_text + "\n"

    return text.strip()