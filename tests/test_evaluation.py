from src.evaluation.metrics import accuracy
from src.evaluation.evaluator import evaluate

def test_metrics_handle_missing_values():
    assert accuracy([True,False,None])==0.5
    assert accuracy([None]) is None

def test_evaluation_has_nine_rows_and_marks_provisional_scores(tmp_path):
    rows,metrics=evaluate(tmp_path/"results.csv")
    assert len(rows)==9
    assert all(row["Claim Correct"] in {"Yes","Partial","No"} for row in rows)
    assert all(row["Review Basis"].startswith("AI-assisted provisional") for row in rows)
    assert (tmp_path/"results.csv").exists()
