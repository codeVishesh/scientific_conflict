"""Run prompting experiments while preserving consistent pair inputs."""
from datetime import datetime, timezone
import json, logging, os
from pathlib import Path
from ..data.paper_loader import ROOT, pair_files, load_pair, get_paper_text
from ..prompting.prompt_manager import build_prompt
from ..llm.client import generate

STRATEGIES = ("zero_shot", "few_shot", "comparative")
logger = logging.getLogger(__name__)

def run_experiments(pair_filter: str | None = None, strategy_filter: str | None = None, input_mode: str = "abstract_only") -> int:
    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env")
    except ImportError:
        pass
    count = 0
    for path in pair_files():
        pair_key = path.stem
        if pair_filter and pair_key != pair_filter:
            continue
        pair = load_pair(path)
        try:
            # Select exactly once per pair; every strategy receives the same strings.
            text_a = get_paper_text(pair.paper_a, input_mode)
            text_b = get_paper_text(pair.paper_b, input_mode)
            cache_dir = ROOT / "data" / "papers" / pair_key
            cache_dir.mkdir(parents=True, exist_ok=True)
            (cache_dir / f"paper_a_{input_mode}.txt").write_text(text_a, encoding="utf-8")
            (cache_dir / f"paper_b_{input_mode}.txt").write_text(text_b, encoding="utf-8")
        except Exception as exc:
            logger.error("Input selection failed for %s: %s", pair_key, exc)
            strategies = (strategy_filter,) if strategy_filter else STRATEGIES
            for strategy in strategies:
                error_dir = ROOT / "data" / "outputs" / strategy
                error_dir.mkdir(parents=True, exist_ok=True)
                (error_dir / f"{pair_key}.error.json").write_text(json.dumps({
                    "pair_id": pair.pair_id, "strategy": strategy, "error": str(exc),
                    "input_mode": input_mode, "timestamp_utc": datetime.now(timezone.utc).isoformat()
                }, indent=2) + "\n", encoding="utf-8")
            continue
        strategies = (strategy_filter,) if strategy_filter else STRATEGIES
        for strategy in strategies:
            output_dir = ROOT / "data" / "outputs" / strategy
            output_dir.mkdir(parents=True, exist_ok=True)
            target = output_dir / f"{pair_key}.json"
            prompt = build_prompt(pair, text_a, text_b, strategy)
            provider = os.getenv("LLM_PROVIDER", "openai").strip().lower()
            model_name = os.getenv("OLLAMA_MODEL", "qwen2.5:3b") if provider == "ollama" else os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
            metadata = {"provider": provider, "model": model_name, "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                        "input_mode": input_mode, "prompt_version": "1.0", "input_text_sha256": _digest(text_a, text_b)}
            try:
                response, _raw = generate(prompt, pair.pair_id, strategy)
                target.write_text(json.dumps({**response.model_dump(), "run_metadata": metadata}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                logger.info("Saved %s", target.relative_to(ROOT))
                count += 1
            except Exception as exc:
                error = {"pair_id": pair.pair_id, "strategy": strategy, "error": str(exc), "run_metadata": metadata}
                target.with_name(f"{pair_key}.error.json").write_text(json.dumps(error, indent=2) + "\n", encoding="utf-8")
                logger.error("Experiment failed for %s / %s: %s", pair_key, strategy, exc)
    return count

def _digest(a: str, b: str) -> str:
    import hashlib
    return hashlib.sha256((a + "\0" + b).encode("utf-8")).hexdigest()
