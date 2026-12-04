from sqlalchemy.orm import Session

from app.schemas import (
    TechnicalAnalysisFeatures,
    TechnicalEvaluationResult
)

from app.agents.technical.rule_service import (
    get_score
)


def compute_technical_score(
    db: Session,
    features: TechnicalAnalysisFeatures
) -> TechnicalEvaluationResult:

    score_fonctionnel = get_score(
        db,
        f"fonctionnel_{features.complexite_fonctionnelle}"
    )

    score_technique = get_score(
        db,
        f"technique_{features.complexite_technique}"
    )

    score_securite = get_score(
        db,
        f"securite_{features.niveau_securite}"
    )

    score_architecture = get_score(
        db,
        f"architecture_{features.architecture.lower()}"
    )

    score_integration = min(
        features.nb_integrations,
        10
    )

    score_performance = get_score(
        db,
        "performance_base"
    )

    if features.temps_reel:
        score_performance += get_score(
            db,
            "bonus_temps_reel"
        )

    if features.intelligence_artificielle:
        score_performance += get_score(
            db,
            "bonus_ia"
        )

    if features.volume_utilisateurs > 10000:
        score_performance += get_score(
            db,
            "bonus_volume"
        )

    score_performance = min(
        score_performance,
        10
    )

    score_global = round(

        (
            score_fonctionnel
            + score_technique
            + score_securite
            + score_architecture
            + score_integration
            + score_performance

        ) / 6,

        2

    )

    commentaire = "Projet simple."

    if score_global >= 8:

        commentaire = (
            "Projet complexe nécessitant une équipe expérimentée."
        )

    elif score_global >= 6:

        commentaire = (
            "Projet de complexité moyenne."
        )

    return TechnicalEvaluationResult(

        score_fonctionnel=score_fonctionnel,

        score_technique=score_technique,

        score_securite=score_securite,

        score_architecture=score_architecture,

        score_integration=score_integration,

        score_performance=score_performance,

        score_global=score_global,

        commentaire=commentaire

    )