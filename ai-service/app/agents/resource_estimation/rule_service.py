from sqlalchemy.orm import Session

from app.models import ResourceRule


def get_resource_rule(

    db: Session,

    role: str,

    complexity: str

) -> float:

    if not role:
        return 0

    # ========================================================
    # RECHERCHE EXACTE
    # ========================================================

    rule = (

        db.query(
            ResourceRule
        )

        .filter(

            ResourceRule.role == role,

            ResourceRule.complexity == complexity

        )

        .first()

    )

    if rule:

        return float(
            rule.hj
        )

    # ========================================================
    # RECHERCHE INSENSIBLE À LA CASSE
    # ========================================================

    rules = (

        db.query(
            ResourceRule
        )

        .filter(
            ResourceRule.complexity == complexity
        )

        .all()

    )

    role_normalized = (
        role.strip().lower()
    )

    for candidate in rules:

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

            return float(
                candidate.hj
            )

    return 0