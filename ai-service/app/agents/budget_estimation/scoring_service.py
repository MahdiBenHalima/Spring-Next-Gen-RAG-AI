from sqlalchemy.orm import Session

from app.models import DailyRate

from app.schemas import (
    BudgetLine,
    BudgetEstimationResult,
    ResourceEstimation
)


def compute_budget_estimation(
    db: Session,
    estimation: ResourceEstimation
) -> BudgetEstimationResult:

    lignes = []

    total_cost = 0.0

    for resource in estimation.ressources:

        rate = (
            db.query(DailyRate)
            .filter(
                DailyRate.role == resource.role
            )
            .first()
        )

        # ==========================================
        # TARIF MANQUANT
        # ==========================================

        if rate is None:

            raise ValueError(
                f"Aucun tarif journalier configuré "
                f"pour le rôle : {resource.role}"
            )

        # ==========================================
        # TARIF INVALIDE
        # ==========================================

        if rate.price_per_day is None:

            raise ValueError(
                f"Le tarif journalier du rôle "
                f"'{resource.role}' n'est pas configuré."
            )

        if rate.price_per_day < 0:

            raise ValueError(
                f"Le tarif journalier du rôle "
                f"'{resource.role}' ne peut pas être négatif."
            )

        tjm = float(rate.price_per_day)

        # ==========================================
        # CALCUL
        # ==========================================

        cost = (
            resource.charge_hj
            * tjm
        )

        lignes.append(

            BudgetLine(

                role=resource.role,

                charge_hj=resource.charge_hj,

                tjm=tjm,

                cost=round(
                    cost,
                    2
                )

            )

        )

        total_cost += cost

    # ==========================================
    # RESULTAT
    # ==========================================

    return BudgetEstimationResult(

        lignes=lignes,

        total_cost=round(
            total_cost,
            2
        )

    )