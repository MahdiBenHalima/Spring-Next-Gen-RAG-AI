from sqlalchemy.orm import Session

from app.models import DailyRate


def get_daily_rate(

    db: Session,

    role: str

) -> float | None:

    if not role:
        return None

    # ========================================================
    # RECHERCHE EXACTE
    # ========================================================

    rate = (

        db.query(
            DailyRate
        )

        .filter(
            DailyRate.role == role
        )

        .first()

    )

    if rate:

        if rate.price_per_day is None:
            return None

        if rate.price_per_day < 0:
            return None

        return float(
            rate.price_per_day
        )

    # ========================================================
    # RECHERCHE INSENSIBLE À LA CASSE
    # ========================================================

    rates = (
        db.query(
            DailyRate
        )
        .all()
    )

    role_normalized = (
        role.strip().lower()
    )

    for candidate in rates:

        if not candidate.role:
            continue

        candidate_normalized = (
            candidate.role
            .strip()
            .lower()
        )

        if (
            candidate_normalized
            == role_normalized
        ):

            if candidate.price_per_day is None:
                return None

            if candidate.price_per_day < 0:
                return None

            return float(
                candidate.price_per_day
            )

    return None