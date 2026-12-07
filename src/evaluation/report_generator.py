"""Write a cautious report from actual result rows and review status."""
from pathlib import Path
from .evaluator import evaluate
from ..data.paper_loader import ROOT, pair_files, load_pair

def generate_report() -> Path:
    rows, metrics=evaluate()
    lines=["# Scientific Conflict Detection Using Prompting", "", "## Objective and dataset", "This project compares three prompting strategies for identifying scientific disagreements in three paper pairs. Supplied PDF title pages confirm the numeric mapping: Paper 1–2, 3–4, and 5–6 form the three pairs. The user reviewed and approved the gold labels.", "", "## Pair selection and prompt strategies", "The attention pair concerns definitions and evaluation of explanations; the scaling-laws pair compares compute allocation recommendations over time; the dropout pair examines a specific dropout and batch-normalization interaction. Strategies are zero-shot, a synthetic few-shot example, and structured evidence comparison.", "", "## Results", "| Pair | Strategy | Predicted | Gold type | Type correct | Claim correct | Explanation score |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['Pair']} | {r['Strategy']} | {r['Predicted Type'] or 'not run'} | {r['Gold Type']} | {r['Type Correct'] if r['Type Correct'] != '' else 'pending'} | {r['Claim Correct'] or 'pending'} | {r['Explanation Score'] or 'pending'} |")
    accuracies = ", ".join(f"{k}={('not available' if v is None else f'{v:.0%}') }" for k,v in metrics.items())
    failures = [r for r in rows if r["Type Correct"] is False]
    if any(r["Pair"] == "pair3" and r["Strategy"] == "few_shot" for r in failures):
        failure_text = ("Observed failure (pair3, few_shot): the model labeled the relationship contradictory_results, while the approved gold label is definition_scope_mismatch. "
            "Its claim that combining dropout and batch normalization reduces performance is supported by Paper 6, but it overgeneralizes this specific interaction into a contradiction of Paper 5's evidence that dropout can reduce overfitting when used as a regularizer. "
            "The abstract specifies dropout before batch normalization and tests particular architectures; the model missed that scope distinction. Full-paper evidence about placement and training conditions would help, motivating retrieval for Assignment 2.")
    elif failures:
        first = failures[0]
        failure_text = f"Observed type mismatch ({first['Pair']}, {first['Strategy']}): the model predicted {first['Predicted Type']} against approved gold label {first['Gold Type']}. Review the saved response and source passages to determine whether this reflects a scope, method, or taxonomy error."
    else:
        failure_text = "No type mismatch is present in the generated outputs; review the uncertainty fields in those answers for genuine limitations rather than inventing a failure."
    import json
    successful_count = sum(1 for r in rows if r["Predicted Type"])
    metadata = next((json.loads((ROOT/"data"/"outputs"/folder/f"{pair_path.stem}.json").read_text()).get("run_metadata", {})
        for pair_path in pair_files() for folder in ("zero_shot",) if (ROOT/"data"/"outputs"/folder/f"{pair_path.stem}.json").exists()), {})
    model_info = f"Runs used {metadata.get('provider', 'unknown')} / {metadata.get('model', 'unknown')} in {metadata.get('input_mode', 'unknown')} mode."
    completion_text = f"{successful_count} of 9 pair/strategy experiments completed."
    lines += ["", "Type accuracy against approved gold labels by strategy: " + accuracies + ". Claim correctness and explanation ratings are AI-assisted provisional assessments (see Review Basis in the CSV), not human-confirmed scores.", "", "## Limitations and failure analysis", failure_text, "The user approved the gold labels. The comparisons use abstracts, which give broad findings but omit experimental conditions and detailed evidence locations; this limits confident decisions about direct contradiction versus context. The saved uncertainty fields should be checked against full papers. Retrieval with citations is a useful Assignment 2 extension; specialized reviewer roles can be explored in Assignment 3.", "", "## Reproducibility and tools", model_info + " " + completion_text + " Python, PyMuPDF, Pydantic, Ollama and AI coding assistance were used. Each output records model, UTC time, prompt version, input mode and text hash.", ""]
    path=ROOT/"reports"/"assignment1_report.md"; path.write_text("\n".join(lines),encoding="utf-8"); return path
