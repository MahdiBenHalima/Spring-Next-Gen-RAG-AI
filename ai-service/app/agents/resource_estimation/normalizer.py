from app.schemas import ResourceEstimation


def normalize_resource_estimation(result: dict):

    result.setdefault(
        "ressources",
        []
    )

    result.setdefault(
        "total_hj",
        0
    )

    ressources = []

    for item in result["ressources"]:

        if not isinstance(item, dict):
            continue

        role = item.get("role")

        charge = item.get("charge_hj")

        if role is None:
            continue

        if charge is None:
            charge = 0

        ressources.append({

            "role": role,

            "charge_hj": int(charge)

        })

    result["ressources"] = ressources

    if result["total_hj"] == 0:

        result["total_hj"] = sum(

            r["charge_hj"]

            for r in ressources

        )

    return ResourceEstimation.model_validate(result)