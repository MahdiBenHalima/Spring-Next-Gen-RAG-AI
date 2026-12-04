from sqlalchemy.orm import Session

from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from app.core.config import settings

from app.agents.resource_estimation.prompt import (
    RESOURCE_ESTIMATION_PROMPT,
    RESOURCE_FALLBACK_ESTIMATION_PROMPT
)

from app.agents.resource_estimation.scoring_service import (
    compute_resource_estimation
)

from app.schemas import (
    ResourceEstimationRequest,
    ResourceFeatures,
    ResourceEstimation,
    RequiredRole
)

from app.common.json_cleaner import clean_json
from app.common.pdf_service import generate_pdf
from app.common.history_service import save_history

from app import models


# ============================================================
# NORMALISATION BOOLEAN
# ============================================================

def _safe_bool(value, default=False):

    if isinstance(value, bool):
        return value

    if isinstance(value, str):

        value = value.strip().lower()

        if value in {
            "true",
            "yes",
            "oui",
            "1",
            "present",
            "présent"
        }:
            return True

        if value in {
            "false",
            "no",
            "non",
            "0",
            "absent"
        }:
            return False

    if isinstance(value, int):

        if value == 1:
            return True

        if value == 0:
            return False

    return default


# ============================================================
# NORMALISATION COMPLEXITÉ
# ============================================================

def _safe_complexity(value):

    if not isinstance(value, str):
        return "moyenne"

    value = value.strip().lower()

    value = (
        value
        .replace("é", "e")
        .replace("è", "e")
        .replace("ê", "e")
    )

    mapping = {

        "faible": "faible",

        "low": "faible",

        "simple": "faible",

        "moyenne": "moyenne",

        "medium": "moyenne",

        "moderate": "moyenne",

        "moderee": "moyenne",

        "elevee": "elevee",

        "high": "elevee",

        "complexe": "elevee",

        "complex": "elevee"
    }

    return mapping.get(
        value,
        "moyenne"
    )


# ============================================================
# NORMALISATION LISTE
# ============================================================

def _safe_string_list(value):

    if not isinstance(value, list):
        return []

    result = []

    for item in value:

        if isinstance(item, str):

            item = item.strip()

            if item:
                result.append(item)

    return result


# ============================================================
# NORMALISATION NOMBRE
# ============================================================

def _safe_float(value):

    if value is None:
        return None

    try:

        number = float(value)

        if number < 0:
            return None

        return number

    except:

        return None


# ============================================================
# NORMALISATION PROFILS
# ============================================================

def _safe_required_roles(value):

    if not isinstance(value, list):
        return []

    roles = []

    for item in value:

        # ----------------------------------------------------
        # Format attendu : objet
        # ----------------------------------------------------

        if not isinstance(item, dict):
            continue

        role = item.get("role")

        if not isinstance(role, str):
            continue

        role = role.strip()

        if not role:
            continue

        # ----------------------------------------------------
        # Quantité
        # ----------------------------------------------------

        quantity = item.get(
            "quantity",
            1
        )

        try:

            quantity = int(quantity)

        except:

            quantity = 1

        if quantity <= 0:
            quantity = 1

        # ----------------------------------------------------
        # Charge
        # ----------------------------------------------------

        charge_hj = _safe_float(
            item.get("charge_hj")
        )

        # ----------------------------------------------------
        # TJM
        # ----------------------------------------------------

        tjm = _safe_float(
            item.get("tjm")
        )

        # ----------------------------------------------------
        # Création
        # ----------------------------------------------------

        try:

            required_role = RequiredRole(

                role=role,

                quantity=quantity,

                description=item.get(
                    "description",
                    ""
                ) or "",

                skills=_safe_string_list(
                    item.get("skills", [])
                ),

                experience_general=item.get(
                    "experience_general"
                ),

                experience_specific=item.get(
                    "experience_specific"
                ),

                education=item.get(
                    "education"
                ),

                certifications=_safe_string_list(
                    item.get("certifications", [])
                ),

                languages=_safe_string_list(
                    item.get("languages", [])
                ),

                charge_hj=charge_hj,

                tjm=tjm
            )

            roles.append(
                required_role
            )

        except Exception as exc:

            pass  # Sensitive debug output omitted

    return roles


# ============================================================
# NORMALISATION RESOURCE FEATURES
# ============================================================

def _normalize_resource_features(raw) -> ResourceFeatures:

    if not isinstance(raw, dict):

        raw = {}

    allowed_fields = {

        "frontend",
        "backend",
        "mobile",
        "api_rest",
        "base_donnees",
        "docker",
        "cloud",
        "microservices",
        "ia",
        "reporting",
        "authentification",
        "migration",
        "interfacage",
        "complexite",
        "required_roles"
    }

    safe_data = {}

    for field in allowed_fields:

        if field in raw:

            safe_data[field] = raw[field]

    required_roles = _safe_required_roles(
        safe_data.get(
            "required_roles",
            []
        )
    )

    return ResourceFeatures(

        frontend=_safe_bool(
            safe_data.get("frontend"),
            False
        ),

        backend=_safe_bool(
            safe_data.get("backend"),
            False
        ),

        mobile=_safe_bool(
            safe_data.get("mobile"),
            False
        ),

        api_rest=_safe_bool(
            safe_data.get("api_rest"),
            False
        ),

        base_donnees=_safe_bool(
            safe_data.get("base_donnees"),
            False
        ),

        docker=_safe_bool(
            safe_data.get("docker"),
            False
        ),

        cloud=_safe_bool(
            safe_data.get("cloud"),
            False
        ),

        microservices=_safe_bool(
            safe_data.get("microservices"),
            False
        ),

        ia=_safe_bool(
            safe_data.get("ia"),
            False
        ),

        reporting=_safe_bool(
            safe_data.get("reporting"),
            False
        ),

        authentification=_safe_bool(
            safe_data.get("authentification"),
            False
        ),

        migration=_safe_bool(
            safe_data.get("migration"),
            False
        ),

        interfacage=_safe_bool(
            safe_data.get("interfacage"),
            False
        ),

        complexite=_safe_complexity(
            safe_data.get("complexite")
        ),

        required_roles=required_roles
    )


# ============================================================
# EXTRACTION LLM
# ============================================================

def _extract_resource_features(
    tender: str
) -> ResourceFeatures:

    llm = ChatOllama(

        model=settings.LLM_MODEL,

        base_url=settings.OLLAMA_BASE_URL,

        temperature=0.0,

        num_predict=4096
    )

    prompt = ChatPromptTemplate.from_template(
        RESOURCE_ESTIMATION_PROMPT
    )

    chain = prompt | llm

    response = chain.invoke({

        "tender": tender

    })

    raw_content = response.content

    pass  # Sensitive debug output omitted
    pass  # Sensitive debug output omitted
    pass  # Sensitive debug output omitted
    pass  # Sensitive debug output omitted
    pass  # Sensitive debug output omitted

    try:

        cleaned = clean_json(
            raw_content
        )

    except Exception as exc:

        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted
        pass  # Sensitive debug output omitted

        cleaned = {}

    features = _normalize_resource_features(
        cleaned
    )

    pass  # Sensitive debug output omitted
    pass  # Sensitive debug output omitted
    pass  # Sensitive debug output omitted

    pass  # Sensitive debug output omitted

    pass  # Sensitive debug output omitted

    pass  # Sensitive debug output omitted

    pass  # Sensitive debug output omitted

    pass  # Sensitive debug output omitted

    return features


# ============================================================
# ESTIMATION LLM D'UN PROFIL MANQUANT
# ============================================================

def estimate_missing_role_values(
    role: RequiredRole,
    complexity: str
):

    llm = ChatOllama(

        model=settings.LLM_MODEL,

        base_url=settings.OLLAMA_BASE_URL,

        temperature=0.1,

        num_predict=512
    )

    prompt = ChatPromptTemplate.from_template(
        RESOURCE_FALLBACK_ESTIMATION_PROMPT
    )

    chain = prompt | llm

    response = chain.invoke({

        "role": role.role,

        "description": role.description,

        "skills": ", ".join(
            role.skills
        ),

        "experience_general":
            role.experience_general
            or "non précisée",

        "experience_specific":
            role.experience_specific
            or "non précisée",

        "education":
            role.education
            or "non précisée",

        "certifications":
            ", ".join(
                role.certifications
            ),

        "complexity": complexity

    })

    raw_content = response.content

    pass  # Sensitive debug output omitted
    pass  # Sensitive debug output omitted
    pass  # Sensitive debug output omitted
    pass  # Sensitive debug output omitted
    pass  # Sensitive debug output omitted

    try:

        cleaned = clean_json(
            raw_content
        )

    except Exception as exc:

        pass  # Sensitive debug output omitted

        return None

    if not isinstance(
        cleaned,
        dict
    ):
        return None

    charge_hj = _safe_float(
        cleaned.get("charge_hj")
    )

    tjm = _safe_float(
        cleaned.get("tjm")
    )

    confidence = _safe_float(
        cleaned.get("confidence")
    )

    if charge_hj is None:
        charge_hj = 0

    if tjm is None:
        tjm = 0

    if confidence is None:
        confidence = 0.0

    confidence = max(
        0.0,
        min(
            confidence,
            1.0
        )
    )

    return {

        "charge_hj": charge_hj,

        "tjm": tjm,

        "confidence": confidence
    }


# ============================================================
# MAIN RESOURCE ESTIMATION
# ============================================================

def estimate_resources(

    request: ResourceEstimationRequest,

    db: Session,

    input_type="TEXT",

    input_file_name=None,

    input_file_path=None

) -> ResourceEstimation:

    # ========================================================
    # EXTRACTION
    # ========================================================

    features = _extract_resource_features(
        request.tender
    )

    # ========================================================
    # CALCUL
    # ========================================================

    result = compute_resource_estimation(

        db,

        features,

        estimate_missing_role_values
    )

    # ========================================================
    # DATABASE
    # ========================================================

    estimation = models.ResourceEstimation(

        tender=request.tender,

        estimation_json=result.model_dump_json(
            indent=2
        )

    )

    db.add(
        estimation
    )

    db.commit()

    db.refresh(
        estimation
    )

    # ========================================================
    # PDF
    # ========================================================

    pdf_path = generate_pdf(

        title="Resource Estimation",

        data=result

    )

    # ========================================================
    # HISTORY
    # ========================================================

    save_history(

        db=db,

        agent_name="resource_estimation",

        input_type=input_type,

        input_text=request.tender,

        input_json=features.model_dump(),

        input_file_name=input_file_name,

        input_file_path=input_file_path,

        output_json=result.model_dump(),

        output_pdf_path=pdf_path,

        status="SUCCESS"

    )

    # ========================================================
    # RESULT
    # ========================================================

    return result