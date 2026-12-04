import json

from app.schemas import (
    FinancialEstimationRequest,
    ResourceEstimationRequest
)

from app.agents.resource_estimation.service import (
    estimate_resources
)

from app.agents.financial.compute_service import (
    compute_financial_estimation
)

from app.models import (
    FinancialEstimation as FinancialEstimationModel
)


def estimate_financial(
    db,
    request: FinancialEstimationRequest
):

    # ==========================================
    # RESOURCE ESTIMATION
    # ==========================================

    resource_estimation = estimate_resources(
        request=ResourceEstimationRequest(
            tender=request.tender
        ),
        db=db
    )

    # ==========================================
    # FINANCIAL ESTIMATION
    # ==========================================

    financial_estimation = (
        compute_financial_estimation(
            db,
            resource_estimation
        )
    )

    # ==========================================
    # DATABASE
    # ==========================================

    record = FinancialEstimationModel(

        resource_estimation_json=json.dumps(
            resource_estimation.model_dump(),
            ensure_ascii=False
        ),

        financial_json=json.dumps(
            financial_estimation.model_dump(),
            ensure_ascii=False
        )

    )

    db.add(record)

    db.commit()

    db.refresh(record)

    return financial_estimation