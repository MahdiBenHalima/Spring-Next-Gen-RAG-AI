from app.schemas import GeneratedSpecification


def normalize_specification(result: dict):

    result.setdefault("contexte", "")

    result.setdefault("objectifs", [])

    result.setdefault("fonctionnalites", [])

    result.setdefault("exigences_techniques", [])

    result.setdefault("contraintes", [])

    result.setdefault("livrables", [])

    result.setdefault("planning", [])

    planning = []

    for item in result["planning"]:

        if not isinstance(item, dict):
            continue

        phase = str(item.get("phase", "")).strip()

        if not phase:
            continue



        taches = (
            item.get("taches")
            or item.get("activites")
            or item.get("etapes")
            or []
        )

        if not isinstance(taches, list):
            taches = [str(taches)]

        planning.append({

            "phase": phase,

            "taches": taches

        })

    result["planning"] = planning

    return GeneratedSpecification.model_validate(result)