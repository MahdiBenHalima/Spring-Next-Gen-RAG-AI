from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import BusinessContext
from app.schemas import (
    BusinessContextCreate,
    BusinessContextResponse
)

router = APIRouter(
    prefix="/api/v1/business-context",
    tags=["Business Context"]
)


# =====================================================
# CREATE
# =====================================================

@router.post("/", response_model=BusinessContextResponse)
def create_business_context(
    payload: BusinessContextCreate,
    db: Session = Depends(get_db)
):

    context = BusinessContext(

        company_name=payload.company_name,

        sector=payload.sector,

        go_no_go_criteria=payload.go_no_go_criteria,

        available_skills=payload.available_skills,

        pricing_policy=payload.pricing_policy,

        risk_policy=payload.risk_policy,

        min_budget=payload.min_budget,

        max_risks=payload.max_risks,

        ia_required=payload.ia_required,

        min_technical_score=payload.min_technical_score

    )

    db.add(context)

    db.commit()

    db.refresh(context)

    return context


# =====================================================
# GET LATEST
# =====================================================

@router.get(
    "/latest",
    response_model=BusinessContextResponse
)
def get_latest_business_context(
    db: Session = Depends(get_db)
):

    context = (

        db.query(BusinessContext)

        .order_by(
            BusinessContext.created_at.desc()
        )

        .first()

    )

    if not context:

        raise HTTPException(
            status_code=404,
            detail="Business context not found."
        )

    return context


# =====================================================
# UPDATE
# =====================================================

@router.put(
    "/{context_id}",
    response_model=BusinessContextResponse
)
def update_business_context(

    context_id: str,

    payload: BusinessContextCreate,

    db: Session = Depends(get_db)

):

    context = (

        db.query(BusinessContext)

        .filter(
            BusinessContext.id == context_id
        )

        .first()

    )

    if not context:

        raise HTTPException(

            status_code=404,

            detail="Business context not found."

        )

    context.company_name = payload.company_name

    context.sector = payload.sector

    context.go_no_go_criteria = payload.go_no_go_criteria

    context.available_skills = payload.available_skills

    context.pricing_policy = payload.pricing_policy

    context.risk_policy = payload.risk_policy

    context.min_budget = payload.min_budget

    context.max_risks = payload.max_risks

    context.ia_required = payload.ia_required

    context.min_technical_score = payload.min_technical_score

    db.commit()

    db.refresh(context)

    return context


# =====================================================
# DELETE
# =====================================================

@router.delete("/{context_id}")
def delete_business_context(

    context_id: str,

    db: Session = Depends(get_db)

):

    context = (

        db.query(BusinessContext)

        .filter(
            BusinessContext.id == context_id
        )

        .first()

    )

    if not context:

        raise HTTPException(

            status_code=404,

            detail="Business context not found."

        )

    db.delete(context)

    db.commit()

    return {

        "message": "Business context deleted successfully."

    }