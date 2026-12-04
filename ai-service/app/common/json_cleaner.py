from typing import Any


def clean_json(data: Any) -> Any:

    if isinstance(data, dict):

        cleaned = {}

        for key, value in data.items():

            value = clean_json(value)

            if value in (None, "", [], {}):
                continue

            cleaned[key] = value

        return cleaned

    if isinstance(data, list):

        cleaned = []

        for item in data:

            item = clean_json(item)

            if item in (None, "", [], {}):
                continue

            cleaned.append(item)

        return cleaned

    return data