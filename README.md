# Scientific Conflict Detection Using Prompting

A small, reproducible Assignment 1 project for comparing scientific claims with LLM prompting. It implements three strategies, structured JSON responses, evaluation templates, and PDF text ingestion. It does not implement retrieval, embeddings, vector databases, or agents.

## Paper pairs

The six PDFs supplied in `Papers/` are mapped in numeric order:

| Pair | Supplied files | Papers |
|---|---|---|
| 1 | Paper 1 and Paper 2 | Jain & Wallace (2019), *Attention is not Explanation*; Wiegreffe & Pinter (2019), *Attention is not not Explanation* |
| 2 | Paper 3 and Paper 4 | Kaplan et al. (2020), *Scaling Laws for Neural Language Models*; Hoffmann et al. (2022), *Training Compute-Optimal Large Language Models* |
| 3 | Paper 5 and Paper 6 | Srivastava et al. (2014), *Dropout*; Li et al. (2019), *Understanding the Disharmony Between Dropout and Batch Normalization by Variance Shift* |

The numeric mapping was checked against the supplied PDF title pages. The original PDFs stay in `Papers/`; the input JSON records their paths instead of duplicating large source files under `data/papers/`.

## Architecture

- `data/inputs/`: pair metadata, research questions, draft labels and PDF paths.
- `data/papers/`: reserved location for future managed/downloaded copies.
- `src/data/`: Pydantic metadata validation, PDF extraction and input selection.
- `src/prompting/` and `prompts/`: zero-shot, few-shot with a separate synthetic example, and evidence comparison.
- `src/llm/`: OpenAI SDK call with JSON Schema output validation.
- `src/pipeline/`: consistent text selection and experiment output saving.
- `src/evaluation/`: type accuracy, CSV template and cautious Markdown report.
- `tests/`: unit tests that do not call the API.

All three strategies receive exactly the same selected text strings per pair. Gold labels are used only for evaluation. Each successful output records the model, UTC timestamp, input mode, prompt version and a hash of the shared paper texts. API/input failures are logged and recorded as `.error.json` files.

## Install and configure

Use Python 3.11 or newer. The default provider is local Ollama; it does not need an API key or make per-token API charges. Install Ollama separately and pull the model configured in `.env` (default: `qwen2.5:3b`).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
ollama pull qwen2.5:3b
```

The example `.env` selects `LLM_PROVIDER=ollama`, `OLLAMA_BASE_URL` and `OLLAMA_MODEL`. Start Ollama and pull the chosen model before running experiments. To use OpenAI instead, set `LLM_PROVIDER=openai` and configure `OPENAI_API_KEY` and `OPENAI_MODEL`. Temperature and output token limit are configurable through `TEMPERATURE` and `MAX_OUTPUT_TOKENS` (default: 1,000). Never commit `.env`.

## Paper text and experiments

The default `abstract_only` mode extracts an explicitly headed abstract, with a conservative fallback for the supplied Chinchilla paper's unheaded abstract between its author note and Introduction. It fails visibly when no abstract is found; it never substitutes invented text. `relevant_sections` selects available abstract/introduction/discussion/conclusion sections and truncates to 12,000 characters per paper. For reviewed custom excerpts, add `manual_excerpt` to each paper record in the pair JSON and use `manual_excerpt` mode. Successfully selected text is cached under `data/papers/pairN/` for inspection and reuse.

```bash
python scripts/download_papers.py
python scripts/run_experiments.py --all
python scripts/run_experiments.py --strategy zero_shot
python scripts/run_experiments.py --pair pair1
python scripts/run_experiments.py --pair pair2 --strategy comparative --input-mode relevant_sections
python scripts/run_experiments.py --all --strategy zero_shot --input-mode manual_excerpt
python scripts/evaluate_results.py
pytest -v
```

Outputs are saved under `data/outputs/{zero_shot,few_shot,comparative}/`. `reports/results.csv` always has nine rows; unrun predictions remain blank. Conflict type correctness is automatic against the draft label. Claim correctness and explanation score are intentionally blank for human review; no semantic similarity is treated as proof of correctness.

## Manual review and scientific limitations

The user reviewed and approved all three gold labels. Supporting evidence points to extracted abstract text on page 1 of each supplied PDF. The project still uses abstracts as its default input, so full-paper details and more precise evidence locations may add nuance.

The evaluation only covers three pairs. Abstracts can omit experimental details needed to distinguish a direct contradiction from a difference in scope, method, or compute assumptions. The report therefore distinguishes unrun experiments and pending review from measured results. RAG with source citations is a reasonable Assignment 2 extension; specialized reviewer roles can be added in Assignment 3 without coupling them to the ingestion or evaluation modules.

## Reproducibility and tools

The project uses Python, PyMuPDF, Pydantic, python-dotenv, pandas, pytest, the OpenAI SDK and the Ollama local HTTP API. AI coding assistance was used to create the project. Set temperature to zero for repeatable settings, keep the same model across strategies, and retain output metadata. Local model responses can still vary across runs and model versions.
