from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.schemas import (
    GoNoGoDecisionRequest,
    GoNoGoResult
)

from app.agents.go_no_go.service import (
    go_no_go_analysis
)

router = APIRouter(
    prefix="/api/v1/go-no-go",
    tags=["Go No Go"]
)


@router.post(
    "/",
    response_model=GoNoGoResult
)
def analyze(
    request: GoNoGoDecisionRequest,
    db: Session = Depends(get_db)
):

    return go_no_go_analysis(
        request=request,
        db=db
    )