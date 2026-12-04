from sqlalchemy.orm import Session

from app.models import TechnicalRule


def get_score(
    db: Session,
    criterion: str
) -> float:

    rule = (
        db.query(TechnicalRule)
        .filter(TechnicalRule.criterion == criterion)
        .first()
    )

    if rule:
        return rule.score

    pass  # Sensitive debug output omitted

    return 0