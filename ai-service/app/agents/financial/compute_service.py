from app.core.config import settings
from app.schemas import (
    FinancialDetail,
    FinancialEstimation
)

from app.agents.financial.rule_service import (
    get_daily_rate
)


def compute_financial_estimation(

    db,

    resource_estimation

) -> FinancialEstimation:

    details = []

    subtotal = 0.0

    missing_rates = []

    estimated_items = []

    missing_resource_rules = []

    # ========================================================
    # RESSOURCES
    # ========================================================

    for resource in resource_estimation.ressources:

        role = resource.role

        hj = int(
            resource.charge_hj
        )

        # ====================================================
        # TJM
        # ====================================================

        daily_rate = resource.daily_rate

        tjm_source = resource.tjm_source

        # ----------------------------------------------------
        # 1. TJM déjà disponible
        # ----------------------------------------------------

        if (
            daily_rate is not None
            and daily_rate > 0
        ):

            pass

        # ----------------------------------------------------
        # 2. DailyRate configuré
        # ----------------------------------------------------

        else:

            daily_rate = get_daily_rate(

                db,

                role

            )

            if (
                daily_rate is not None
                and daily_rate > 0
            ):

                tjm_source = "CONFIGURATION"

            else:

                # ------------------------------------------------
                # On ne bloque PAS le calcul.
                #
                # Le fallback TJM doit être fourni au niveau
                # resource estimation si nécessaire.
                # ------------------------------------------------

                missing_rates.append(
                    role
                )

                daily_rate = None

        # ====================================================
        # CALCUL
        # ====================================================

        if (
            daily_rate is not None
            and daily_rate > 0
        ):

            cost = (
                hj
                * daily_rate
            )

            subtotal += cost

        else:

            cost = None

        # ====================================================
        # ESTIMATION
        # ====================================================

        estimated = (

            resource.estimated

            or resource.hj_source
            == "LLM_ESTIMATION"

            or tjm_source
            == "LLM_ESTIMATION"

        )

        if estimated:

            estimated_items.append(
                role
            )

        # ====================================================
        # DETAIL
        # ====================================================

        details.append(

            FinancialDetail(

                role=role,

                hj=hj,

                daily_rate=daily_rate,

                cost=cost,

                hj_source=resource.hj_source,

                tjm_source=tjm_source,

                estimated=estimated,

                confidence=resource.confidence

            )
        )

    # ========================================================
    # MARGE
    # ========================================================

    margin_percent = settings.PUBLIC_MARGIN_PERCENT

    margin_amount = (

        subtotal
        * margin_percent
        / 100

    )

    total = (

        subtotal
        + margin_amount

    )

    # ========================================================
    # COMPLETUDE
    # ========================================================

    is_complete = (
        len(missing_rates) == 0
    )

    # ========================================================
    # RESULTAT
    # ========================================================

    return FinancialEstimation(

        details=details,

        subtotal=subtotal,

        margin_percent=margin_percent,

        margin_amount=margin_amount,

        total=total,

        missing_rates=missing_rates,

        missing_resource_rules=missing_resource_rules,

        estimated_items=list(
            set(
                estimated_items
            )
        ),

        is_complete=is_complete

    )