"""OpenAI API wrapper with strict JSON-schema output."""
import os
from ..data.metadata_validator import ModelResponse

def generate(prompt: str, pair_id: str, strategy: str) -> tuple[ModelResponse, str]:
    provider = os.getenv("LLM_PROVIDER", "openai").strip().lower()
    if provider == "ollama":
        return _generate_ollama(prompt, pair_id, strategy)
    if provider != "openai":
        raise ValueError(f"Unsupported LLM_PROVIDER: {provider!r}; use 'ollama' or 'openai'.")
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError("OpenAI SDK not installed. Run pip install -r requirements.txt") from exc
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is missing. Copy .env.example to .env and set your key.")
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    schema = ModelResponse.model_json_schema()
    completion = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        temperature=float(os.getenv("TEMPERATURE", "0")),
        max_completion_tokens=int(os.getenv("MAX_OUTPUT_TOKENS", "1500")),
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_schema", "json_schema": {"name": "conflict_analysis", "strict": True, "schema": schema}},
    )
    raw = completion.choices[0].message.content or ""
    response = ModelResponse.model_validate_json(raw)
    response.pair_id = pair_id
    response.strategy = strategy
    return response, raw

def _generate_ollama(prompt: str, pair_id: str, strategy: str) -> tuple[ModelResponse, str]:
    """Use Ollama's local chat API with the Pydantic response schema."""
    try:
        import requests
    except ImportError as exc:
        raise RuntimeError("requests is required for Ollama. Install requirements.txt") from exc
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
    schema = ModelResponse.model_json_schema()
    try:
        response = requests.post(
            f"{base_url}/api/chat",
            json={"model": model, "messages": [{"role": "user", "content": prompt}],
                  "stream": False, "format": schema,
                  "options": {"temperature": float(os.getenv("TEMPERATURE", "0")),
                              "num_predict": int(os.getenv("MAX_OUTPUT_TOKENS", "1500"))}},
            timeout=600,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(f"Ollama request failed at {base_url}: {exc}. Start Ollama and pull {model}.") from exc
    raw = response.json().get("message", {}).get("content", "")
    parsed = ModelResponse.model_validate_json(raw)
    parsed.pair_id = pair_id
    parsed.strategy = strategy
    return parsed, raw
