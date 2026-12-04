from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import DailyRate, ResourceRule
from app.schemas import (
    DailyRateCreate,
    DailyRateResponse
)

router = APIRouter()


@router.get(
    "/available-roles",
    response_model=list[str]
)
def get_available_roles(
    db: Session = Depends(get_db)
):

    roles = (
        db.query(ResourceRule.role)
        .distinct()
        .all()
    )

    return [r[0] for r in roles]

@router.get(
    "/",
    response_model=list[DailyRateResponse]
)
def get_daily_rates(
    db: Session = Depends(get_db)
):
    return db.query(DailyRate).all()


@router.post(
    "/",
    response_model=DailyRateResponse
)
def create_daily_rate(
    request: DailyRateCreate,
    db: Session = Depends(get_db)
):

    role_exists = (
        db.query(ResourceRule)
        .filter(
            ResourceRule.role == request.role
        )
        .first()
    )

    if not role_exists:
        raise HTTPException(
            status_code=404,
            detail="Role not found in Resource Rules"
        )

    existing = (
        db.query(DailyRate)
        .filter(
            DailyRate.role == request.role
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Daily rate already exists"
        )

    rate = DailyRate(
        role=request.role,
        price_per_day=request.price_per_day
    )

    db.add(rate)
    db.commit()
    db.refresh(rate)

    return rate


@router.put(
    "/{rate_id}",
    response_model=DailyRateResponse
)
def update_daily_rate(
    rate_id: int,
    request: DailyRateCreate,
    db: Session = Depends(get_db)
):

    rate = (
        db.query(DailyRate)
        .filter(
            DailyRate.id == rate_id
        )
        .first()
    )

    if not rate:
        raise HTTPException(
            status_code=404,
            detail="Daily rate not found"
        )

    rate.price_per_day = request.price_per_day

    db.commit()
    db.refresh(rate)

    return rate


@router.delete("/{rate_id}")
def delete_daily_rate(
    rate_id: int,
    db: Session = Depends(get_db)
):

    rate = (
        db.query(DailyRate)
        .filter(
            DailyRate.id == rate_id
        )
        .first()
    )

    if not rate:
        raise HTTPException(
            status_code=404,
            detail="Daily rate not found"
        )

    db.delete(rate)
    db.commit()

    return {
        "message": "Daily rate deleted"
    }