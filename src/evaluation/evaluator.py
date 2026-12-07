"""Evaluate saved responses and preserve manual-review fields as blank."""
import json
from pathlib import Path
import csv
from ..data.paper_loader import ROOT, pair_files, load_pair
from .metrics import accuracy

FIELDS = ["Pair", "Strategy", "Predicted Type", "Gold Type", "Type Correct", "Claim Correct", "Explanation Score", "Review Basis"]

def evaluate(output_csv: str | Path | None = None) -> tuple[list[dict], dict[str, float | None]]:
    review_path=ROOT/"reports"/"ai_assisted_scores.csv"
    provisional={}
    if review_path.exists():
        with review_path.open(newline="",encoding="utf-8") as f:
            for entry in csv.DictReader(f):
                provisional[(entry["Pair"],entry["Strategy"])]=entry
    rows=[]
    for input_path in pair_files():
        pair=load_pair(input_path)
        for strategy, folder in (("zero_shot","zero_shot"),("few_shot","few_shot"),("comparative","comparative")):
            result_path=ROOT/"data"/"outputs"/folder/f"{input_path.stem}.json"
            predicted=""
            if result_path.exists():
                try: predicted=json.loads(result_path.read_text(encoding="utf-8")).get("conflict_type", "")
                except (json.JSONDecodeError, OSError): predicted=""
            gold=pair.gold_label.conflict_type
            review=provisional.get((input_path.stem,strategy),{})
            rows.append({"Pair": input_path.stem, "Strategy": strategy, "Predicted Type": predicted, "Gold Type": gold,
                "Type Correct": (predicted == gold) if predicted else "",
                "Claim Correct": review.get("Claim Correct (AI review)",""),
                "Explanation Score": review.get("Explanation Score (AI review 1-5)",""),
                "Review Basis": "AI-assisted provisional; human confirmation needed" if review else ""})
    for key in ("Type Correct", "Claim Correct", "Explanation Score"):
        if key == "Type Correct":
            metrics={s:accuracy([r[key] if r["Strategy"]==s and isinstance(r[key],bool) else None for r in rows]) for s in ("zero_shot","few_shot","comparative")}
        else: continue
    target=Path(output_csv) if output_csv else ROOT/"reports"/"results.csv"
    target.parent.mkdir(parents=True,exist_ok=True)
    with target.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS); writer.writeheader(); writer.writerows(rows)
    return rows,metrics
