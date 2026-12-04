from app.schemas import ROIRequest, ROIResponse


def calculate_roi(request: ROIRequest) -> ROIResponse:

    # ============================================================
    # NORMALISATION DU MODE
    # ============================================================

    mode = request.mode.strip().upper()

    if mode not in ["DIRECT", "PRODUCTIVITY"]:

        raise ValueError(
            "Mode must be DIRECT or PRODUCTIVITY."
        )

    # ============================================================
    # VALIDATION INVESTISSEMENT
    # ============================================================

    if request.investment <= 0:

        raise ValueError(
            "Investment must be greater than 0."
        )

    # ============================================================
    # CALCUL DES GAINS ANNUELS
    # ============================================================

    if mode == "DIRECT":

        if request.annual_gains is None:

            raise ValueError(
                "annual_gains is required in DIRECT mode."
            )

        annual_gains = request.annual_gains

    else:

        if request.hours_saved_per_month is None:

            raise ValueError(
                "hours_saved_per_month is required "
                "in PRODUCTIVITY mode."
            )

        if request.hourly_cost is None:

            raise ValueError(
                "hourly_cost is required "
                "in PRODUCTIVITY mode."
            )

        if request.hours_saved_per_month < 0:

            raise ValueError(
                "hours_saved_per_month cannot be negative."
            )

        if request.hourly_cost < 0:

            raise ValueError(
                "hourly_cost cannot be negative."
            )

        annual_gains = (
            request.hours_saved_per_month
            * request.hourly_cost
            * 12
        )

    # ============================================================
    # GAINS ANNUELS <= 0
    # ============================================================

    if annual_gains <= 0:

        roi = -100.0

        payback_months = None

        analysis = (
            "Selon les hypothèses saisies, le projet "
            "n'est pas financièrement rentable. "
            "Les gains annuels attendus sont nuls "
            "ou négatifs."
        )

        return ROIResponse(

            mode=mode,

            investment=round(
                request.investment,
                2
            ),

            annual_gains=round(
                annual_gains,
                2
            ),

            roi=roi,

            payback_months=payback_months,

            analysis=analysis

        )

    # ============================================================
    # CALCUL ROI
    # ============================================================

    roi = (
        (
            annual_gains
            - request.investment
        )
        / request.investment
    ) * 100

    # ============================================================
    # CALCUL PAYBACK
    # ============================================================

    payback_months = (
        request.investment
        / annual_gains
    ) * 12

    # ============================================================
    # ANALYSE FINANCIÈRE
    # ============================================================

    if roi > 0:

        analysis = (
            "Le projet présente une rentabilité financière "
            "favorable selon les hypothèses saisies. "
            f"L'investissement initial de "
            f"{request.investment:,.2f} € permettrait de générer "
            f"des gains annuels estimés à "
            f"{annual_gains:,.2f} €, pour un ROI de "
            f"{roi:.2f} % et un délai de récupération "
            f"estimé à {payback_months:.2f} mois."
        )

    else:

        analysis = (
            "Selon les hypothèses saisies, le projet "
            "n'est pas financièrement rentable. "
            f"Les gains annuels estimés à "
            f"{annual_gains:,.2f} € ne permettent pas "
            f"de couvrir suffisamment l'investissement initial "
            f"de {request.investment:,.2f} €."
        )

    # ============================================================
    # RÉSULTAT
    # ============================================================

    return ROIResponse(

        mode=mode,

        investment=round(
            request.investment,
            2
        ),

        annual_gains=round(
            annual_gains,
            2
        ),

        roi=round(
            roi,
            2
        ),

        payback_months=round(
            payback_months,
            2
        ),

        analysis=analysis

    )