"""Build prompts from a fixed, strategy-independent input bundle."""
from pathlib import Path
import json
from ..data.metadata_validator import PairInput

ROOT = Path(__file__).resolve().parents[2]
PROMPT_FILES = {"zero_shot": "zero_shot.txt", "few_shot": "few_shot.txt", "comparative": "evidence_comparison.txt"}

def build_prompt(pair: PairInput, text_a: str, text_b: str, strategy: str) -> str:
    if strategy not in PROMPT_FILES:
        raise ValueError(f"Unknown prompting strategy: {strategy}")
    instruction = (ROOT / "prompts" / PROMPT_FILES[strategy]).read_text(encoding="utf-8")
    context = {"pair_id": pair.pair_id, "domain": pair.domain, "research_question": pair.research_question,
        "paper_a": {"title": pair.paper_a.title, "text": text_a},
        "paper_b": {"title": pair.paper_b.title, "text": text_b}}
    brevity = ("\n\nOutput constraints: keep each claim, explanation, and evidence field concise (at most one or two sentences); "
               "list no more than three brief uncertainties. Include every field required by the response schema.")
    return instruction + brevity + "\n\nPAPER INPUT (JSON):\n" + json.dumps(context, ensure_ascii=False)
