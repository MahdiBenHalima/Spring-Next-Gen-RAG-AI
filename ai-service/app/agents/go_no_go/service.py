from sqlalchemy.orm import Session

from app.schemas import (
    GoNoGoDecisionRequest,
    GoNoGoResult
)

from app.agents.go_no_go.scoring_service import (
    compute_go_no_go_score
)

from app.agents.go_no_go.business_context_service import (
    get_business_context
)

from app import models


def go_no_go_analysis(
    request: GoNoGoDecisionRequest,
    db: Session
) -> GoNoGoResult:

    # =====================================
    # BUSINESS CONTEXT
    # =====================================

    business_context = get_business_context(db)

    # =====================================
    # RESULTATS DES AGENTS
    # =====================================

    technical_result = request.technical_result

    resource_result = request.resource_result

    budget_result = request.budget_result

    risk_result = request.risk_result

    # =====================================
    # EXTRACTION DES VALEURS
    # =====================================

    score_technique = technical_result.score_global

    total_hj = resource_result.total_hj

    total_cost = budget_result.total_cost

    risques = risk_result.risques

    # =====================================
    # GO / NO GO
    # =====================================

    result = compute_go_no_go_score(

        db=db,

        score_technique=score_technique,

        total_hj=total_hj,

        total_cost=total_cost,

        risques=risques,

        business_context=business_context

    )

    # =====================================
    # SAUVEGARDE
    # =====================================

    analysis = models.GoNoGoAnalysis(

        tender=request.tender,

        decision=result.decision,

        score_global=result.score_global,

        analysis_json=result.model_dump_json(
            indent=2
        )

    )

    db.add(analysis)

    db.commit()

    db.refresh(analysis)

    return result