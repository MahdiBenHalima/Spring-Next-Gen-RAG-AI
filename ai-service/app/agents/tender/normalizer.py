from app.schemas import GeneratedTender


def normalize_tender(result: dict):

    result.setdefault("contexte", "")

    result.setdefault("objet", "")

    result.setdefault("description", "")

    result.setdefault("exigences", [])

    result.setdefault("criteres_evaluation", [])

    result.setdefault("delais", [])

    result.setdefault("livrables", [])

    result.setdefault("conditions", [])

    return GeneratedTender.model_validate(result)