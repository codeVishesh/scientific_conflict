"""Validate structured model output."""
import json
from ..data.metadata_validator import ModelResponse

def parse_response(raw: str) -> ModelResponse:
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Model returned invalid JSON: {exc}") from exc
    return ModelResponse.model_validate(value)
