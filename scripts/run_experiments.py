#!/usr/bin/env python3
"""Run one or more prompting experiments."""
import argparse, logging
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.pipeline.assignment1_pipeline import run_experiments
from src.utils.logger import configure_logging

def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    choice=parser.add_mutually_exclusive_group(required=False)
    choice.add_argument("--all",action="store_true",help="Run all three pairs (the default if --pair is omitted)")
    choice.add_argument("--pair",choices=("pair1","pair2","pair3"))
    parser.add_argument("--strategy",choices=("zero_shot","few_shot","comparative"))
    parser.add_argument("--input-mode",choices=("abstract_only","relevant_sections","manual_excerpt"),default="abstract_only")
    args=parser.parse_args(); configure_logging()
    count=run_experiments(args.pair,args.strategy,args.input_mode)
    logging.info("Successful experiments: %d",count)
    if not count: logging.warning("No experiments completed; see errors above.")

if __name__=="__main__": main()
