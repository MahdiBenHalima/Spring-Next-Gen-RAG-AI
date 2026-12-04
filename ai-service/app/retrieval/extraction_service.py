import fitz
from docx import Document
from pptx import Presentation


def extract_text(file_path: str, extension: str) -> str:
    if extension == ".pdf":
        return extract_pdf_text(file_path)

    if extension == ".docx":
        return extract_docx_text(file_path)

    if extension == ".pptx":
        return extract_pptx_text(file_path)

    raise ValueError("Format non supporté.")


def extract_pdf_text(file_path: str) -> str:
    document = fitz.open(file_path)
    pages = []

    for index, page in enumerate(document, start=1):
        text = page.get_text("text")
        pages.append(f"\n--- PAGE {index} ---\n{text}")

    document.close()
    return "\n".join(pages)


def extract_docx_text(file_path: str) -> str:
    document = Document(file_path)
    paragraphs = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            paragraphs.append(paragraph.text.strip())

    return "\n".join(paragraphs)


def extract_pptx_text(file_path: str) -> str:
    presentation = Presentation(file_path)
    slides = []

    for index, slide in enumerate(presentation.slides, start=1):
        slides.append(f"\n--- SLIDE {index} ---")

        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                slides.append(shape.text.strip())

    return "\n".join(slides)