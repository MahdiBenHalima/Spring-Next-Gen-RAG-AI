import json
from sqlalchemy.orm import Session

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from app.core.config import settings

from app.agents.risk_analysis.prompt import (
    RISK_ANALYSIS_PROMPT
)

from app.schemas import (
    RiskAnalysisRequest,
    RiskAnalysisResult
)

from app.common.json_cleaner import clean_json
from app.common.pdf_service import generate_pdf
from app.common.history_service import save_history

from app import models


def analyze_risks(

    request: RiskAnalysisRequest,

    db: Session,

    input_type="TEXT",

    input_file_name=None,

    input_file_path=None

) -> RiskAnalysisResult:

    llm = ChatOllama(

        model=settings.LLM_MODEL,

        base_url=settings.OLLAMA_BASE_URL,

        temperature=0.2

    )

    parser = JsonOutputParser(

        pydantic_object=RiskAnalysisResult

    )

    prompt = ChatPromptTemplate.from_template(

        RISK_ANALYSIS_PROMPT

    )

    inputs = {

        "tender": request.tender,

        "technical_score": request.technical_score,

        "total_hj": request.total_hj,

        "total_cost": request.total_cost,

        "available_skills": (
            ", ".join(request.available_skills)
            if request.available_skills
            else "Non disponible"
        )

    }

    try:

        chain = prompt | llm | parser

        result = chain.invoke(inputs)

    except Exception as ex:

        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted

        raw_chain = prompt | llm

        raw_response = raw_chain.invoke(inputs)

        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted

        cleaned = clean_json(json.loads(raw_response.content.strip().removeprefix('```json').removesuffix('```').strip()))

        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted

        result = RiskAnalysisResult.model_validate(cleaned)

    else:

        result = clean_json(result)

        result = RiskAnalysisResult.model_validate(result)

    risk_analysis = models.RiskAnalysis(

        tender=request.tender,

        risks_json=result.model_dump_json(
            indent=2
        )

    )

    db.add(risk_analysis)

    db.commit()

    db.refresh(risk_analysis)

    pdf_path = generate_pdf(

        title="Risk Analysis",

        data=result

    )

    save_history(

        db=db,

        agent_name="risk_analysis",

        input_type=input_type,

        input_text=request.tender,

        input_json={

            "technical_score": request.technical_score,

            "total_hj": request.total_hj,

            "total_cost": request.total_cost,

            "available_skills": request.available_skills

        },

        input_file_name=input_file_name,

        input_file_path=input_file_path,

        output_json=result.model_dump(),

        output_pdf_path=pdf_path,

        status="SUCCESS"

    )

    return result