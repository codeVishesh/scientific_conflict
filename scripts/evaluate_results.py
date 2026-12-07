#!/usr/bin/env python3
"""Generate the results CSV and Markdown report."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.evaluation.evaluator import evaluate
from src.evaluation.report_generator import generate_report

if __name__=="__main__":
    rows,metrics=evaluate()
    report=generate_report()
    print(f"Wrote reports/results.csv ({len(rows)} rows)")
    print("Type accuracy:",metrics)
    print(f"Wrote {report}")
