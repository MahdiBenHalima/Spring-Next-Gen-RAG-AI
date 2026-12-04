from app.core.config import settings
from sqlalchemy.orm import Session

from app.agents.go_no_go.rule_service import (
    get_go_no_go_rule
)

from app.schemas import (
    GoNoGoResult
)


def compute_go_no_go_score(

    db: Session,

    score_technique: float,

    total_hj: float,

    total_cost: float,

    risques: list,

    business_context=None

) -> GoNoGoResult:

    score_global = 0

    points_forts = []

    points_faibles = []

    recommandations = []

    risques_majeurs = []

    # =====================================
    # SCORE TECHNIQUE
    # =====================================

    if score_technique >= 8:

        score_global += 5

        points_forts.append(
            "Complexité technique maîtrisée"
        )

    elif score_technique >= 6:

        score_global += 2

    else:

        score_global -= 3

        points_faibles.append(
            "Complexité technique élevée"
        )

    # =====================================
    # CHARGE
    # =====================================

    if total_hj > settings.PUBLIC_HIGH_EFFORT_HJ:

        score_global += get_go_no_go_rule(
            db,
            "charge_elevee"
        )

        points_faibles.append(
            f"Charge importante ({total_hj} HJ)"
        )

    else:

        score_global += get_go_no_go_rule(
            db,
            "charge_normale"
        )

    # =====================================
    # BUDGET
    # =====================================

    if total_cost > settings.PUBLIC_HIGH_BUDGET:

        score_global += get_go_no_go_rule(
            db,
            "budget_eleve"
        )

        points_forts.append(
            f"Budget élevé ({total_cost} €)"
        )

    else:

        score_global += get_go_no_go_rule(
            db,
            "budget_faible"
        )

    # =====================================
    # RISQUES
    # =====================================

    nb_risques_hauts = 0

    for risque in risques:

        if risque.niveau.lower() in [

            "haute",
            "élevé",
            "élevée",
            "high"

        ]:

            nb_risques_hauts += 1

            risques_majeurs.append(
                risque.categorie
            )

    if nb_risques_hauts >= settings.PUBLIC_RISK_THRESHOLD:

        score_global += get_go_no_go_rule(
            db,
            "risque_eleve"
        )

        points_faibles.append(
            f"{nb_risques_hauts} risques élevés"
        )

    else:

        score_global += get_go_no_go_rule(
            db,
            "risque_faible"
        )

    # =====================================
    # BUSINESS CONTEXT
    # =====================================

    if business_context:

        skills = str(
            business_context.available_skills
        ).lower()

        risk_policy = str(
            business_context.risk_policy
        ).lower()

        sector = str(
            business_context.sector
        ).lower()

        pricing_policy = str(
            business_context.pricing_policy
        ).lower()

        # ---------------------------------
        # IA disponible
        # ---------------------------------

        if "ia" in skills:

            score_global += 2

            points_forts.append(
                "Compétence IA disponible"
            )

        else:

            score_global -= 3

            points_faibles.append(
                "Compétence IA indisponible"
            )

        # ---------------------------------
        # Politique de risque
        # ---------------------------------

        if (

            "stricte" in risk_policy

            and

            len(risques_majeurs) >= 2

        ):

            score_global -= 3

            points_faibles.append(
                "Politique de risque stricte"
            )

        # ---------------------------------
        # Secteur stratégique
        # ---------------------------------

        if sector in [

            "santé",
            "banque",
            "defense",
            "défense"

        ]:

            score_global += 2

            points_forts.append(
                "Secteur stratégique"
            )

        # ---------------------------------
        # Politique tarifaire
        # ---------------------------------

        if (

            "premium" in pricing_policy

            and

            total_cost < settings.PUBLIC_PREMIUM_MIN_BUDGET

        ):

            score_global -= 2

            points_faibles.append(
                "Budget inférieur à la politique premium"
            )

        # =====================================
        # REGLES CONFIGURABLES PAR L'ADMIN
        # =====================================

        if total_cost < business_context.min_budget:

            score_global -= 5

            points_faibles.append(

                f"Budget inférieur au minimum autorisé ({business_context.min_budget} €)"

            )

        if score_technique < business_context.min_technical_score:

            score_global -= 5

            points_faibles.append(

                f"Score technique inférieur au seuil ({business_context.min_technical_score})"

            )

        if len(risques_majeurs) > business_context.max_risks:

            score_global -= 5

            points_faibles.append(

                f"Nombre de risques ({len(risques_majeurs)}) supérieur au maximum autorisé ({business_context.max_risks})"

            )

        if business_context.ia_required:

            if "ia" not in skills:

                score_global -= 5

                points_faibles.append(

                    "Compétence IA obligatoire absente"

                )

    # =====================================
    # DECISION
    # =====================================

    if score_global >= settings.PUBLIC_GO_THRESHOLD:

        decision = "GO"

        justification = (

            "Le projet satisfait les critères techniques, financiers et métier définis par l'entreprise."

        )

        recommandations.append(

            "Préparer la réponse à l'appel d'offres."

        )

    else:

        decision = "NO_GO"

        justification = (

            "Le projet ne respecte pas un ou plusieurs critères métier de l'entreprise."

        )

        recommandations.append(

            "Réviser les critères ou renoncer à répondre."

        )

    recommandations.append(

        "Valider le planning et les ressources avant tout engagement."

    )

    return GoNoGoResult(

        decision=decision,

        score_global=round(
            score_global,
            2
        ),

        score_technique=score_technique,

        total_hj=total_hj,

        total_cost=total_cost,

        risques_majeurs=risques_majeurs,

        points_forts=points_forts,

        points_faibles=points_faibles,

        recommandations=recommandations,

        justification=justification

    )