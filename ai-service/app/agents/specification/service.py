from sqlalchemy.orm import Session

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from app.core.config import settings
from app.agents.specification.prompt import SPECIFICATION_PROMPT
from app.schemas import (
    SpecificationGenerationRequest,
)
from app.common.json_cleaner import clean_json
from app.agents.specification.normalizer import normalize_specification
from app.models import GeneratedSpecification

from app.common.pdf_service import generate_pdf

from app.common.history_service import save_history

def generate_specification(
    request: SpecificationGenerationRequest,
    db: Session
):

    llm = ChatOllama(
        model=settings.LLM_MODEL,
        base_url=settings.OLLAMA_BASE_URL,
        temperature=0.2
    )

    parser = JsonOutputParser()

    prompt = ChatPromptTemplate.from_template(
        SPECIFICATION_PROMPT
    )

    chain = prompt | llm | parser

    result = chain.invoke({
        "user_need": request.user_need
    })

    # Nettoyage récursif
    result = clean_json(result)

    # Normalisation robuste
    result = normalize_specification(result)

    # Sauvegarde en base
    specification = GeneratedSpecification(
        user_need=request.user_need,
        specification_json=result.model_dump_json(indent=2)
    )
    pdf_path = generate_pdf(

        title="Specification",

        data=result

    )
    result.pdf_path = pdf_path

    db.add(specification)

    db.commit()

    db.refresh(specification)

    save_history(

        db=db,

        agent_name="specification_generation",

        input_type="TEXT",

        input_text=request.user_need,

        input_json=request.model_dump(),

        output_json=result.model_dump(),

        output_pdf_path=pdf_path,

        status="SUCCESS"

    )

    return result