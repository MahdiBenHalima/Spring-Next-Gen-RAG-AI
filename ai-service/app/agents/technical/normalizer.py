from app.schemas import TechnicalAnalysisFeatures


def normalize_technical(result: dict):

    result.setdefault(
        "complexite_fonctionnelle",
        "moyenne"
    )

    result.setdefault(
        "complexite_technique",
        "moyenne"
    )

    result.setdefault(
        "niveau_securite",
        "moyenne"
    )

    result.setdefault(
        "architecture",
        "monolithique"
    )

    result.setdefault(
        "nb_integrations",
        0
    )

    result.setdefault(
        "temps_reel",
        False
    )

    result.setdefault(
        "intelligence_artificielle",
        False
    )

    result.setdefault(
        "criticite",
        "moyenne"
    )

    result.setdefault(
        "volume_utilisateurs",
        0
    )

    return TechnicalAnalysisFeatures.model_validate(result)