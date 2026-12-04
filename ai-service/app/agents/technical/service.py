from sqlalchemy.orm import Session

from app.schemas import (
    TechnicalAnalysisRequest,
    TechnicalEvaluationResult
)

from app.agents.technical.analysis_service import (
    analyze_technical_requirements
)

from app.agents.technical.scoring_service import (
    compute_technical_score
)


def evaluate_technical(
    request: TechnicalAnalysisRequest,
    db: Session
) -> TechnicalEvaluationResult:

    features = analyze_technical_requirements(
        request
    )

    result = compute_technical_score(
        db,
        features
    )

    return TechnicalAnalysisResponse(

        agent="technical_analysis",

        features=features,

        evaluation=result

    )