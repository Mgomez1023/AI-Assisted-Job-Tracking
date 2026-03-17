import json
import re
from typing import Any


JSON_BLOCK_PATTERN = re.compile(r"```json\s*(\{.*?\})\s*```", re.DOTALL)


def parse_json_block(text: str) -> dict[str, Any] | None:
    match = JSON_BLOCK_PATTERN.search(text)
    if not match:
        return None

    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError:
        return None


def strip_json_block(text: str) -> str:
    return JSON_BLOCK_PATTERN.sub("", text).strip()


def parse_json_object(text: str) -> dict[str, Any] | None:
    stripped = text.strip()
    if stripped.startswith("{") and stripped.endswith("}"):
        try:
            return json.loads(stripped)
        except json.JSONDecodeError:
            return None

    block = parse_json_block(text)
    if block:
        return block

    return None
