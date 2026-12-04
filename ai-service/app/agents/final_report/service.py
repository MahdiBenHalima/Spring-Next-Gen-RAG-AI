import json

from sqlalchemy.orm import Session

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_ollama import ChatOllama

from app.core.config import settings

from app.agents.final_report.prompt import (
    FINAL_REPORT_PROMPT
)

from app.agents.go_no_go.business_context_service import (
    get_business_context
)

from app.common.json_cleaner import clean_json

from app.schemas import (

    FinalReportRequest,

    FinalReportResult,

    FinalReportLLMResult

)
from app.common.report_generator import (
    generate_final_report_pdf
)

from app.common.history_service import (
    save_history
)

from app import models


def generate_final_report(

    request: FinalReportRequest,

    db: Session

) -> FinalReportResult:

    llm = ChatOllama(

        model=settings.LLM_MODEL,

        base_url=settings.OLLAMA_BASE_URL,

        temperature=0.2,

        num_predict = 8192

    )

    parser = JsonOutputParser(

        pydantic_object=FinalReportLLMResult

    )

    prompt = ChatPromptTemplate.from_template(

        FINAL_REPORT_PROMPT

    )

    # =====================================
    # RESULTATS DES AGENTS
    # =====================================

    technical = request.technical_result

    resources = request.resource_result

    financial = request.financial_result

    budget = request.budget_result

    risks = request.risk_result

    go_no_go = request.go_no_go_result

    roi = request.roi_result

    # =====================================
    # BUSINESS CONTEXT
    # =====================================

    business_context = get_business_context(db)

    # =====================================
    # CONTEXTE GLOBAL
    # =====================================

    analysis_context = {

        "tender": request.tender,

        "technical": technical.model_dump(),

        "resources": resources.model_dump(),
        "financial": financial.model_dump(),

        "roi": roi.model_dump() if roi else None,

        "budget": budget.model_dump(),

        "risks": risks.model_dump(),

        "go_no_go": go_no_go.model_dump(),

        "business_context": {

            "company_name": business_context.company_name,

            "sector": business_context.sector,

            "available_skills": business_context.available_skills,

            "pricing_policy": business_context.pricing_policy,

            "risk_policy": business_context.risk_policy,

            "min_budget": business_context.min_budget,

            "max_risks": business_context.max_risks,

            "min_technical_score": business_context.min_technical_score,

            "ia_required": business_context.ia_required

        }

        if business_context

        else {}

    }

    chain = prompt | llm | parser

    result = chain.invoke(

        {

            "analysis": json.dumps(

                analysis_context,

                indent=2,

                ensure_ascii=False

            )

        }

    )

    result = clean_json(result)

    pass  # Sensitive debug output omitted
    pass  # Sensitive debug output omitted
    pass  # Sensitive debug output omitted

    llm_result = FinalReportLLMResult.model_validate(
        result
    )

    final_report = FinalReportResult(

        cover_page=llm_result.cover_page,

        executive_summary=llm_result.executive_summary,

        tender_presentation=llm_result.tender_presentation,

        requirements_analysis=llm_result.requirements_analysis,

        technical_study=llm_result.technical_study,

        resource_analysis=llm_result.resource_analysis,

        financial_analysis=llm_result.financial_analysis,

        risk_analysis=llm_result.risk_analysis,

        go_no_go_analysis=llm_result.go_no_go_analysis,

        action_plan=llm_result.action_plan,

        conclusion=llm_result.conclusion,

        technical_result=technical,

        resource_result=resources,

        budget_result=budget,

        risk_result=risks,
        financial_result=financial,

        go_no_go_result=go_no_go,


        roi_result=roi


    )

    # =====================================
    # PDF
    # =====================================

    pdf_path = generate_final_report_pdf(
        final_report
    )

    final_report.pdf_path = pdf_path

    # =====================================
    # DATABASE
    # =====================================

    report = models.FinalReport(

        tender=request.tender,

        report_json=final_report.model_dump_json(
            indent=2
        ),

        pdf_path=pdf_path

    )

    db.add(report)

    db.commit()

    db.refresh(report)

    # =====================================
    # HISTORY
    # =====================================

    save_history(

        db=db,

        agent_name="final_report",

        input_type="TEXT",

        input_text=request.tender,

        input_json=analysis_context,

        output_json=final_report.model_dump(),

        output_pdf_path=pdf_path,

        status="SUCCESS"

    )

    return final_report