import json

def safe_parse(text : str | None):
    try:
        if text is None:
            return None
        return json.loads(text)
    except json.JSONDecodeError:
        return None