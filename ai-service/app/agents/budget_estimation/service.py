from sqlalchemy.orm import Session

from app.schemas import (
    BudgetEstimationRequest,
    BudgetEstimationResult,
    ResourceEstimationRequest
)

from app.agents.resource_estimation.service import (
    estimate_resources
)

from app.agents.budget_estimation.scoring_service import (
    compute_budget_estimation
)

from app.common.pdf_service import generate_pdf
from app.common.history_service import save_history

from app import models


def estimate_budget(
    request: BudgetEstimationRequest,
    db: Session,
    input_type="TEXT",
    input_file_name=None,
    input_file_path=None
) -> BudgetEstimationResult:

    resource_result = estimate_resources(
        request=ResourceEstimationRequest(
            tender=request.tender
        ),
        db=db,
        input_type=input_type,
        input_file_name=input_file_name,
        input_file_path=input_file_path
    )

    result = compute_budget_estimation(
        db=db,
        estimation=resource_result
    )

    budget = models.BudgetEstimation(
        tender=request.tender,
        budget_json=result.model_dump_json(
            indent=2
        )
    )

    db.add(budget)

    db.commit()

    db.refresh(budget)

    pdf_path = generate_pdf(
        title="Budget Estimation",
        data=result
    )

    save_history(
        db=db,
        agent_name="budget_estimation",
        input_type=input_type,
        input_text=request.tender,
        output_json=result.model_dump(),
        output_pdf_path=pdf_path,
        status="SUCCESS"
    )

    return result