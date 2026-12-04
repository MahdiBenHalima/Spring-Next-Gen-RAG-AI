from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import ResourceRule

from app.schemas import (
    ResourceRuleCreate
)

from fastapi import HTTPException


router = APIRouter(
    prefix="/api/v1/resource-rules",
    tags=["Resource Rules"]
)


@router.get("/")
def get_rules(

        db: Session = Depends(get_db)

):

    return db.query(

        ResourceRule

    ).order_by(

        ResourceRule.role,

        ResourceRule.complexity

    ).all()

@router.post("/")
def create_rule(

        request: ResourceRuleCreate,

        db: Session = Depends(get_db)

):

    rule = ResourceRule(

        role=request.role,

        complexity=request.complexity,

        hj=request.hj

    )

    db.add(rule)

    db.commit()

    db.refresh(rule)

    return rule

@router.put("/{rule_id}")
def update_rule(

        rule_id: int,

        request: ResourceRuleCreate,

        db: Session = Depends(get_db)

):

    rule = db.query(

        ResourceRule

    ).filter(

        ResourceRule.id == rule_id

    ).first()

    if not rule:

        raise HTTPException(

            status_code=404,

            detail="Rule not found"

        )

    rule.role = request.role

    rule.complexity = request.complexity

    rule.hj = request.hj

    db.commit()

    db.refresh(rule)

    return rule

@router.delete("/{rule_id}")
def delete_rule(

        rule_id: int,

        db: Session = Depends(get_db)

):

    rule = db.query(

        ResourceRule

    ).filter(

        ResourceRule.id == rule_id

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