from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from app.core.config import settings

from app.agents.technical.analysis_prompt import (
    TECHNICAL_ANALYSIS_PROMPT
)

from app.schemas import (
    TechnicalAnalysisRequest,
    TechnicalAnalysisFeatures
)

from app.common.json_cleaner import clean_json

from app.agents.technical.normalizer import (
    normalize_technical
)


def analyze_technical_requirements(
    request: TechnicalAnalysisRequest
) -> TechnicalAnalysisFeatures:

    # ============================================================
    # LLM
    # ============================================================

    llm = ChatOllama(

        model=settings.LLM_MODEL,

        base_url=settings.OLLAMA_BASE_URL,

        temperature=0.0,

        num_predict=2048
    )

    # ============================================================
    # JSON PARSER
    # ============================================================

    parser = JsonOutputParser(
        pydantic_object=TechnicalAnalysisFeatures
    )

    # ============================================================
    # PROMPT
    # ============================================================

    prompt = ChatPromptTemplate.from_template(
        TECHNICAL_ANALYSIS_PROMPT
    )

    # ============================================================
    # CHAIN
    # ============================================================

    chain = prompt | llm | parser

    # ============================================================
    # ANALYSIS
    # ============================================================

    try:

        result = chain.invoke({

            "tender": request.tender

        })

    except Exception as exc:

        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted

        raise RuntimeError(
            "Unable to generate a valid technical analysis "
            "from the LLM."
        ) from exc

    # ============================================================
    # CLEAN JSON
    # ============================================================

    result = clean_json(result)

    # ============================================================
    # NORMALIZATION
    # ============================================================

    result = normalize_technical(result)

    # ============================================================
    # PYDANTIC VALIDATION
    # ============================================================

    result = TechnicalAnalysisFeatures.model_validate(
        result
    )

    # ============================================================
    # RETURN
    # ============================================================

    return result