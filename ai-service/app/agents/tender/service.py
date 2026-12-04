from sqlalchemy.orm import Session

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from app.core.config import settings

from app.agents.tender.prompt import (
    TENDER_GENERATION_PROMPT
)

from app.schemas import (
    TenderGenerationRequest,
    GeneratedTender
)

from app.common.json_cleaner import (
    clean_json
)

from app.agents.tender.normalizer import (
    normalize_tender
)

from app import models

from app.common.pdf_service import (
    generate_pdf
)

from app.common.history_service import (
    save_history
)


def generate_tender(
    request: TenderGenerationRequest,
    db: Session,
    input_type: str = "TEXT",
    input_file_name: str | None = None,
    input_file_path: str | None = None
) -> GeneratedTender:

    llm = ChatOllama(
        model=settings.LLM_MODEL,
        base_url=settings.OLLAMA_BASE_URL,
        temperature=0.2
    )

    parser = JsonOutputParser(
        pydantic_object=GeneratedTender
    )

    prompt = ChatPromptTemplate.from_template(
        TENDER_GENERATION_PROMPT
    )

    chain = prompt | llm | parser

    result = chain.invoke({

        "specification": request.specification

    })

    result = clean_json(result)

    result = normalize_tender(result)

    tender = models.GeneratedTender(

        specification=request.specification,

        tender_json=result.model_dump_json(
            indent=2
        )

    )

    # Génération automatique du PDF
    pdf_path = generate_pdf(

        title="Tender",

        data=result

    )
    result.pdf_path = pdf_path

    db.add(tender)

    db.commit()

    db.refresh(tender)

    # Sauvegarde de l'historique
    save_history(

        db=db,

        agent_name="tender_generation",

        input_type="TEXT",

        input_text=request.specification,

        input_json=request.model_dump(),

        output_json=result.model_dump(),

        output_pdf_path=pdf_path,

        status="SUCCESS"

    )

    return result