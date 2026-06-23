import re
import json
from typing import Any


def extract_json_from_text(text: str) -> Any:
    """Attempt to extract a JSON object or array from arbitrary text.

    Strategy:
    - Try to find the largest {...} or [...] span and parse it.
    - Fall back to searching for first JSON-looking substring.
    - Raise ValueError if no JSON can be parsed.
    """
    if not text or not isinstance(text, str):
        raise ValueError("No text provided to extract JSON")

    # Normalize common wrappers
    cleaned = text.strip()

    # If text looks like direct JSON, try it first
    try:
        return json.loads(cleaned)
    except Exception:
        pass

    # Try to find the largest {...} block
    brace_matches = list(re.finditer(r"\{", cleaned))
    if brace_matches:
        first_open = brace_matches[0].start()
        last_close = cleaned.rfind('}')
        if last_close > first_open:
            candidate = cleaned[first_open:last_close+1]
            try:
                return json.loads(candidate)
            except Exception:
                pass

    # Try array [...]
    arr_open = cleaned.find('[')
    arr_close = cleaned.rfind(']')
    if arr_open != -1 and arr_close > arr_open:
        candidate = cleaned[arr_open:arr_close+1]
        try:
            return json.loads(candidate)
        except Exception:
            pass

    # Last-resort: find first occurrence of a JSON-like substring using regex (non-greedy)
    obj_match = re.search(r"(\{.*?\})", cleaned, re.DOTALL)
    if obj_match:
        try:
            return json.loads(obj_match.group(1))
        except Exception:
            pass

    arr_match = re.search(r"(\[.*?\])", cleaned, re.DOTALL)
    if arr_match:
        try:
            return json.loads(arr_match.group(1))
        except Exception:
            pass

    raise ValueError("Unable to extract JSON from text")
