from sqlalchemy.orm import Session

from app.models import GoNoGoRule


def get_go_no_go_rule(
    db: Session,
    criterion: str
) -> float:

    rule = (
        db.query(GoNoGoRule)
        .filter(
            GoNoGoRule.criterion == criterion
        )
        .first()
    )

    if rule:
        return rule.score

    return 0