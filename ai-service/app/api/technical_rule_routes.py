from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import TechnicalRule
from app.schemas import TechnicalRuleCreate

router = APIRouter(
    prefix="/api/v1/technical-rules",
    tags=["Technical Rules"]
)


@router.get("/")
def get_rules(
    db: Session = Depends(get_db)
):

    return db.query(
        TechnicalRule
    ).order_by(
        TechnicalRule.criterion
    ).all()


@router.post("/")
def create_rule(
    request: TechnicalRuleCreate,
    db: Session = Depends(get_db)
):

    rule = TechnicalRule(
        criterion=request.criterion,
        score=request.score
    )

    db.add(rule)

    db.commit()

    db.refresh(rule)

    return rule


@router.put("/{rule_id}")
def update_rule(
    rule_id: int,
    request: TechnicalRuleCreate,
    db: Session = Depends(get_db)
):

    rule = db.query(
        TechnicalRule
    ).filter(
        TechnicalRule.id == rule_id
    ).first()

    if not rule:

        raise HTTPException(
            status_code=404,
            detail="Rule not found"
        )

    rule.criterion = request.criterion
    rule.score = request.score

    db.commit()

    db.refresh(rule)

    return rule


@router.delete("/{rule_id}")
def delete_rule(
    rule_id: int,
    db: Session = Depends(get_db)
):

    rule = db.query(
        TechnicalRule
    ).filter(
        TechnicalRule.id == rule_id
    ).first()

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