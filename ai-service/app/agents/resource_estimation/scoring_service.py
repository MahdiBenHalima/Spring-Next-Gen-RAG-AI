from app.core.config import settings
from app.schemas import (
    ResourceItem,
    ResourceEstimation,
    RequiredRole
)

from app.agents.resource_estimation.rule_service import (
    get_resource_rule
)


# ============================================================
# NORMALISATION NOM RÔLE
# ============================================================

def _normalize_role_for_search(
    role: str
) -> str:

    if not isinstance(
        role,
        str
    ):
        return ""

    role = role.strip()

    if not role:
        return ""

    # --------------------------------------------------------
    # Normalisation générale des noms de profils
    # --------------------------------------------------------

    mapping = {

        "chef de projet": "Chef de projet",
        "chef projet": "Chef de projet",
        "project manager": "Chef de projet",
        "project lead": "Chef de projet",

        "team lead": "Team Lead",
        "technical lead": "Team Lead",
        "tech lead": "Team Lead",

        "architecte": "Architecte",
        "architect": "Architecte",
        "architecte logiciel": "Architecte",
        "software architect": "Architecte",

        "backend": "Backend",
        "backend developer": "Backend",
        "backend developer java": "Backend",
        "développeur backend": "Backend",
        "developpeur backend": "Backend",

        "frontend": "Frontend",
        "frontend developer": "Frontend",
        "développeur frontend": "Frontend",
        "developpeur frontend": "Frontend",

        "mobile": "Mobile",
        "mobile developer": "Mobile",
        "développeur mobile": "Mobile",
        "developpeur mobile": "Mobile",

        "dba": "DBA",
        "database administrator": "DBA",
        "database expert": "DBA",
        "administrateur base de données": "DBA",
        "administrateur base de donnees": "DBA",

        "devops": "DevOps",
        "devops engineer": "DevOps",
        "ingénieur devops": "DevOps",
        "ingenieur devops": "DevOps",

        "qa": "QA",
        "quality assurance": "QA",
        "test engineer": "QA",
        "qa engineer": "QA",
        "testeur": "QA",

        "consultant ia": "Consultant IA",
        "expert ia": "Consultant IA",
        "ai engineer": "Consultant IA",
        "ai expert": "Consultant IA",
        "ia engineer": "Consultant IA",
        "data scientist": "Consultant IA",
        "machine learning engineer": "Consultant IA",

        "consultant": "Consultant"
    }

    key = role.lower()

    return mapping.get(
        key,
        role
    )


# ============================================================
# AJOUTER UNE RESSOURCE
# ============================================================

def _add_resource(
    ressources,
    role,
    charge_hj,
    hj_source,
    tjm_source="UNKNOWN",
    daily_rate=None,
    estimated=False,
    confidence=None,
    quantity=1
):

    # --------------------------------------------------------
    # Validation charge
    # --------------------------------------------------------

    if charge_hj is None:
        return 0

    try:

        charge_hj = float(
            charge_hj
        )

    except Exception:

        return 0

    if charge_hj <= 0:
        return 0

    # --------------------------------------------------------
    # Quantité
    # --------------------------------------------------------

    try:

        quantity = int(
            quantity
        )

    except Exception:

        quantity = 1

    if quantity <= 0:
        quantity = 1

    # --------------------------------------------------------
    # Charge totale
    # --------------------------------------------------------

    total_hj = int(
        round(
            charge_hj * quantity
        )
    )

    # --------------------------------------------------------
    # Création ressource
    #
    # Les champs supplémentaires permettent de conserver
    # l'origine de la charge et du TJM.
    # --------------------------------------------------------

    ressources.append(

        ResourceItem(

            role=role,

            charge_hj=total_hj,

            hj_source=hj_source,

            tjm_source=tjm_source,

            daily_rate=daily_rate,

            estimated=estimated,

            confidence=confidence

        )

    )

    return total_hj


# ============================================================
# RECHERCHE CHARGE CONFIGURATION
# ============================================================

def _get_configured_charge(
    db,
    role,
    complexity
):

    try:

        charge = get_resource_rule(
            db,
            role,
            complexity
        )

    except Exception:

        return 0

    if charge is None:
        return 0

    try:

        charge = float(
            charge
        )

    except Exception:

        return 0

    if charge <= 0:
        return 0

    return charge


# ============================================================
# EXTRACTION TJM DEPUIS LE PROFIL
# ============================================================

def _get_required_role_tjm(
    required_role
):

    # --------------------------------------------------------
    # Le champ peut s'appeler tjm ou daily_rate selon
    # la structure du schema.
    # --------------------------------------------------------

    tjm = getattr(
        required_role,
        "tjm",
        None
    )

    if tjm is None:

        tjm = getattr(
            required_role,
            "daily_rate",
            None
        )

    if tjm is None:
        return None

    try:

        tjm = float(
            tjm
        )

    except Exception:

        return None

    if tjm <= 0:
        return None

    return tjm


# ============================================================
# ESTIMATION PRINCIPALE
# ============================================================

def compute_resource_estimation(

    db,

    features,

    fallback_estimator=None

) -> ResourceEstimation:

    ressources = []

    total = 0

    unresolved_roles = []

    processed_roles = set()

    # ========================================================
    # 1. PROFILS EXPLICITEMENT EXTRAITS DE L'AO
    # ========================================================

    required_roles = getattr(

        features,

        "required_roles",

        []

    )

    if not isinstance(
        required_roles,
        list
    ):

        required_roles = []

    for required_role in required_roles:

        # ====================================================
        # PROTECTION
        # ====================================================

        if isinstance(
            required_role,
            dict
        ):

            try:

                required_role = RequiredRole(
                    **required_role
                )

            except Exception:

                continue

        if not isinstance(
            required_role,
            RequiredRole
        ):

            continue

        # ====================================================
        # NOM DU PROFIL
        # ====================================================

        role_name = _normalize_role_for_search(

            getattr(
                required_role,
                "role",
                ""
            )

        )

        if not role_name:
            continue

        role_key = role_name.lower()

        if role_key in processed_roles:
            continue

        processed_roles.add(
            role_key
        )

        # ====================================================
        # QUANTITÉ
        # ====================================================

        quantity = getattr(

            required_role,

            "quantity",

            1

        )

        if quantity is None:
            quantity = 1

        # ====================================================
        # TJM
        #
        # PRIORITÉ :
        #
        # 1. TJM présent dans l'AO
        # 2. DailyRate de la configuration
        # 3. LLM fallback
        # ====================================================

        ao_tjm = _get_required_role_tjm(

            required_role

        )

        daily_rate = ao_tjm

        if ao_tjm is not None:

            tjm_source = "AO"

        else:

            tjm_source = "UNKNOWN"

        # ====================================================
        # CHARGE
        #
        # PRIORITÉ :
        #
        # 1. Charge présente dans l'AO
        # 2. ResourceRule
        # 3. LLM fallback
        # ====================================================

        charge = getattr(

            required_role,

            "charge_hj",

            None

        )

        if charge is not None:

            try:

                charge = float(
                    charge
                )

            except Exception:

                charge = None

        # ----------------------------------------------------
        # SOURCE CHARGE
        # ----------------------------------------------------

        if (
            charge is not None
            and charge > 0
        ):

            hj_source = "AO"

        else:

            charge = _get_configured_charge(

                db,

                role_name,

                features.complexite

            )

            if charge > 0:

                hj_source = "CONFIGURATION"

            else:

                charge = None

                hj_source = "UNKNOWN"

        # ====================================================
        # FALLBACK LLM
        #
        # Le LLM peut fournir :
        #
        # charge_hj
        # tjm
        # daily_rate
        # confidence
        # ====================================================

        estimated = False

        confidence = None

        if (
            charge is None
            or charge <= 0
            or daily_rate is None
        ):

            if fallback_estimator:

                try:

                    estimation = fallback_estimator(

                        required_role,

                        features.complexite

                    )

                except Exception:

                    estimation = None

                if isinstance(
                    estimation,
                    dict
                ):

                    # ----------------------------------------
                    # CHARGE LLM
                    # ----------------------------------------

                    if (
                        charge is None
                        or charge <= 0
                    ):

                        llm_charge = estimation.get(

                            "charge_hj"

                        )

                        if llm_charge is not None:

                            try:

                                llm_charge = float(
                                    llm_charge
                                )

                            except Exception:

                                llm_charge = None

                        if (
                            llm_charge is not None
                            and llm_charge > 0
                        ):

                            charge = llm_charge

                            hj_source = (
                                "LLM_ESTIMATION"
                            )

                            estimated = True

                    # ----------------------------------------
                    # TJM LLM
                    # ----------------------------------------

                    if daily_rate is None:

                        llm_tjm = estimation.get(
                            "tjm"
                        )

                        if llm_tjm is None:

                            llm_tjm = estimation.get(
                                "daily_rate"
                            )

                        if llm_tjm is not None:

                            try:

                                llm_tjm = float(
                                    llm_tjm
                                )

                            except Exception:

                                llm_tjm = None

                        if (
                            llm_tjm is not None
                            and llm_tjm > 0
                        ):

                            daily_rate = llm_tjm

                            tjm_source = (
                                "LLM_ESTIMATION"
                            )

                            estimated = True

                    # ----------------------------------------
                    # CONFIANCE
                    # ----------------------------------------

                    confidence = estimation.get(

                        "confidence"

                    )

        # ====================================================
        # AJOUT PROFIL
        # ====================================================

        if (
            charge is not None
            and charge > 0
        ):

            added = _add_resource(

                ressources,

                role_name,

                charge,

                hj_source,

                tjm_source=tjm_source,

                daily_rate=daily_rate,

                quantity=quantity,

                estimated=estimated,

                confidence=confidence

            )

            total += added

        else:

            unresolved_roles.append(

                role_name

            )

    # ========================================================
    # 2. PROFILS TECHNIQUES AUTOMATIQUES
    #
    # Ces profils sont ajoutés uniquement s'ils sont détectés
    # techniquement et ne sont pas déjà présents dans l'AO.
    # ========================================================

    # ========================================================
    # BACKEND
    # ========================================================

    if (
        features.backend
        and "backend" not in processed_roles
    ):

        backend = _get_configured_charge(

            db,

            "Backend",

            features.complexite

        )

        if features.api_rest:
            backend += settings.PUBLIC_RESOURCE_API_HJ

        if features.microservices:
            backend += settings.PUBLIC_RESOURCE_MICROSERVICES_HJ

        if features.authentification:
            backend += settings.PUBLIC_RESOURCE_AUTH_HJ

        if features.interfacage:
            backend += settings.PUBLIC_RESOURCE_INTEGRATION_HJ

        if features.ia:
            backend += settings.PUBLIC_RESOURCE_AI_HJ

        if backend > 0:

            total += _add_resource(

                ressources,

                "Backend",

                backend,

                "CONFIGURATION",

                tjm_source="CONFIGURATION"

            )

    # ========================================================
    # FRONTEND
    # ========================================================

    if (
        features.frontend
        and "frontend" not in processed_roles
    ):

        frontend = _get_configured_charge(

            db,

            "Frontend",

            features.complexite

        )

        if features.reporting:
            frontend += settings.PUBLIC_RESOURCE_REPORTING_HJ

        if frontend > 0:

            total += _add_resource(

                ressources,

                "Frontend",

                frontend,

                "CONFIGURATION",

                tjm_source="CONFIGURATION"

            )

    # ========================================================
    # MOBILE
    # ========================================================

    if (
        features.mobile
        and "mobile" not in processed_roles
    ):

        mobile = _get_configured_charge(

            db,

            "Mobile",

            features.complexite

        )

        if mobile > 0:

            total += _add_resource(

                ressources,

                "Mobile",

                mobile,

                "CONFIGURATION",

                tjm_source="CONFIGURATION"

            )

    # ========================================================
    # DBA
    # ========================================================

    if (
        features.base_donnees
        and "dba" not in processed_roles
    ):

        dba = _get_configured_charge(

            db,

            "DBA",

            features.complexite

        )

        if features.migration:
            dba += settings.PUBLIC_RESOURCE_MIGRATION_HJ

        if dba > 0:

            total += _add_resource(

                ressources,

                "DBA",

                dba,

                "CONFIGURATION",

                tjm_source="CONFIGURATION"

            )

    # ========================================================
    # DEVOPS
    # ========================================================

    if (
        (
            features.docker
            or features.cloud
        )
        and "devops" not in processed_roles
    ):

        devops = _get_configured_charge(

            db,

            "DevOps",

            features.complexite

        )

        if devops > 0:

            total += _add_resource(

                ressources,

                "DevOps",

                devops,

                "CONFIGURATION",

                tjm_source="CONFIGURATION"

            )

    # ========================================================
    # QA
    # ========================================================
    #
    # QA n'est PAS ajouté automatiquement.
    #
    # Il doit être détecté dans l'AO.
    #
    # Exemple :
    #
    # "Ingénieur QA"
    # "Testeur"
    # "Quality Assurance"
    #
    # Le prompt d'extraction doit transformer ces profils
    # en required_roles.
    #
    # ========================================================

    # ========================================================
    # CONSULTANT IA
    # ========================================================
    #
    # Consultant IA n'est PAS créé automatiquement uniquement
    # parce que features.ia == True.
    #
    # Il doit être réellement demandé dans l'AO.
    #
    # ========================================================

    # ========================================================
    # ARCHITECTE / TEAM LEAD / CONSULTANTS / AUTRES PROFILS
    # ========================================================
    #
    # Ils sont traités automatiquement s'ils sont présents
    # dans required_roles.
    #
    # Aucun nom de profil n'est imposé ici.
    #
    # Cela permet de gérer :
    #
    # Expert 1
    # Expert 2
    # Expert sécurité
    # Expert cloud
    # Consultant fonctionnel
    # Architecte
    # etc.
    #
    # ========================================================

    # ========================================================
    # RESULTAT FINAL
    # ========================================================

    return ResourceEstimation(

        ressources=ressources,

        total_hj=int(
            total
        ),

        unresolved_roles=unresolved_roles

    )