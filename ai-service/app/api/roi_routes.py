from fastapi import APIRouter, HTTPException

from app.schemas import (
    ROIRequest,
    ROIResponse
)

from app.services.roi_service import (
    calculate_roi
)


router = APIRouter(
    prefix="/api/v1/roi",
    tags=["ROI"]
)


@router.post(
    "/calculate",
    response_model=ROIResponse
)
def calculate_roi_endpoint(
    request: ROIRequest
):

    try:

        return calculate_roi(request)

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )