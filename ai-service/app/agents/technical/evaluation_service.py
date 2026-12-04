from app.agents.requirements.service import extract_requirements_agent


def compute_scores(tender_id: str):

    extraction = extract_requirements_agent(
        tender_id=tender_id
    )

    score_methodologie = 0
    score_architecture = 0
    score_securite = 0
    score_interoperabilite = 0
    score_scalabilite = 0

    technologies = extraction.technologies_imposees

    contraintes = extraction.contraintes_reglementaires

    # Architecture

    if "Angular" in str(technologies):
        score_architecture += 2

    if "Spring Boot" in str(technologies):
        score_architecture += 2

    if "FastAPI" in str(technologies):
        score_architecture += 2

    if "Docker" in str(technologies):
        score_architecture += 1

    if "PostgreSQL" in str(technologies):
        score_architecture += 1

    # Sécurité

    texte = str(contraintes).lower()

    if "jwt" in texte:
        score_securite += 2

    if "audit" in texte:
        score_securite += 2

    if "confident" in texte:
        score_securite += 2

    # Scalabilité

    if len(extraction.objectifs) >= 5:
        score_scalabilite += 2

    if len(extraction.exigences_techniques) >= 5:
        score_scalabilite += 2

    score_global = (
        score_methodologie
        + score_architecture
        + score_securite
        + score_interoperabilite
        + score_scalabilite
    )

    return {

        "score_methodologie": score_methodologie,

        "score_architecture": score_architecture,

        "score_securite": score_securite,

        "score_interoperabilite": score_interoperabilite,

        "score_scalabilite": score_scalabilite,

        "score_global": score_global,

        "commentaire": "Calcul automatique basé sur la grille métier"

    }