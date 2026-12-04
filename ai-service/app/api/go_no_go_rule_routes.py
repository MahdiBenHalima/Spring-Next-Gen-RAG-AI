from sqlalchemy.orm import Session

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException

from app.core.database import get_db
from app.models import GoNoGoRule

from app.schemas import (
    GoNoGoRuleCreate,
    GoNoGoRuleResponse
)

router = APIRouter(
    prefix="/api/v1/go-no-go-rules",
    tags=["Go No Go Rules"]
)


@router.post(
    "/",
    response_model=GoNoGoRuleResponse
)
def create_rule(
    request: GoNoGoRuleCreate,
    db: Session = Depends(get_db)
):

    existing = (
        db.query(GoNoGoRule)
        .filter(
            GoNoGoRule.criterion == request.criterion
        )
        .first()
    )

    if existing:

        raise HTTPException(
            status_code=400,
            detail="Rule already exists"
        )

    rule = GoNoGoRule(

        criterion=request.criterion,

        score=request.score,

        description=request.description

    )

    db.add(rule)

    db.commit()

    db.refresh(rule)

    return rule


@router.get(
    "/",
    response_model=list[GoNoGoRuleResponse]
)
def get_rules(
    db: Session = Depends(get_db)
):

    return db.query(
        GoNoGoRule
    ).all()


@router.put(
    "/{rule_id}",
    response_model=GoNoGoRuleResponse
)
def update_rule(
    rule_id: int,
    request: GoNoGoRuleCreate,
    db: Session = Depends(get_db)
):

    rule = (
        db.query(GoNoGoRule)
        .filter(
            GoNoGoRule.id == rule_id
        )
        .first()
    )

    if not rule:

        raise HTTPException(
            status_code=404,
            detail="Rule not found"
        )

    rule.criterion = request.criterion
    rule.score = request.score
    rule.description = request.description

    db.commit()

    db.refresh(rule)

    return rule


@router.delete(
    "/{rule_id}"
)
def delete_rule(
    rule_id: int,
    db: Session = Depends(get_db)
):

    rule = (
        db.query(GoNoGoRule)
        .filter(
            GoNoGoRule.id == rule_id
        )
        .first()
    )

    if not rule:

        raise HTTPException(
            status_code=404,
            detail="Rule not found"
        )

    db.delete(rule)

    db.commit()

    return {
        "message": "Rule deleted"
    }