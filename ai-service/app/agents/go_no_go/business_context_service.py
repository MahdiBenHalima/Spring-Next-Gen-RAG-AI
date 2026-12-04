from sqlalchemy.orm import Session

from app.models import BusinessContext


def get_business_context(
    db: Session
):

    return (
        db.query(
            BusinessContext
        )
        .first()
    )