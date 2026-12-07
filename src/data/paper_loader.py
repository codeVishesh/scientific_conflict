"""Load pair records and choose consistent paper text for all strategies."""
import json
from pathlib import Path
from .metadata_validator import PairInput
from .pdf_extractor import extract_text, extract_abstract, extract_relevant_sections

ROOT = Path(__file__).resolve().parents[2]

def load_pair(path: str | Path) -> PairInput:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return PairInput.model_validate(data)

def pair_files() -> list[Path]:
    return sorted((ROOT / "data" / "inputs").glob("pair*.json"))

def get_paper_text(paper, input_mode: str) -> str:
    manual = getattr(paper, "manual_excerpt", "")
    if input_mode == "manual_excerpt":
        if not manual.strip():
            raise ValueError(f"Manual excerpt missing for: {paper.title}. Add manual_excerpt to pair input JSON.")
        return manual.strip()
    path = (ROOT / paper.pdf_path).resolve()
    if not path.is_file():
        raise FileNotFoundError(f"PDF not found for {paper.title}: {path}")
    full_text = extract_text(path)
    selected = extract_abstract(full_text) if input_mode == "abstract_only" else extract_relevant_sections(full_text)
    if not selected:
        raise ValueError(f"Could not select {input_mode} text from {path}; add a reviewed manual_excerpt instead.")
    return selected
