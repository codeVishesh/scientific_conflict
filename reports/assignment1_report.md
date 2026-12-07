# Scientific Conflict Detection Using Prompting

## Objective and dataset
This project compares three prompting strategies for identifying scientific disagreements in three paper pairs. Supplied PDF title pages confirm the numeric mapping: Paper 1–2, 3–4, and 5–6 form the three pairs. The user reviewed and approved the gold labels.

## Pair selection and prompt strategies
The attention pair concerns definitions and evaluation of explanations; the scaling-laws pair compares compute allocation recommendations over time; the dropout pair examines a specific dropout and batch-normalization interaction. Strategies are zero-shot, a synthetic few-shot example, and structured evidence comparison.

## Results
| Pair | Strategy | Predicted | Gold type | Type correct | Claim correct | Explanation score |
|---|---|---|---|---|---|---|
| pair1 | zero_shot | methodological_disagreement | methodological_disagreement | True | Yes | 4 |
| pair1 | few_shot | contradictory_results | methodological_disagreement | False | Partial | 3 |
| pair1 | comparative | methodological_disagreement | methodological_disagreement | True | Partial | 3 |
| pair2 | zero_shot | methodological_disagreement | outdated_information | False | Partial | 3 |
| pair2 | few_shot | definition_scope_mismatch | outdated_information | False | No | 2 |
| pair2 | comparative | effect_size_disagreement | outdated_information | False | Partial | 3 |
| pair3 | zero_shot | methodological_disagreement | definition_scope_mismatch | False | Yes | 4 |
| pair3 | few_shot | contradictory_results | definition_scope_mismatch | False | Partial | 3 |
| pair3 | comparative | effect_size_disagreement | definition_scope_mismatch | False | Yes | 4 |

Type accuracy against approved gold labels by strategy: zero_shot=33%, few_shot=0%, comparative=33%. Claim correctness and explanation ratings are AI-assisted provisional assessments (see Review Basis in the CSV), not human-confirmed scores.

## Limitations and failure analysis
Observed failure (pair3, few_shot): the model labeled the relationship contradictory_results, while the approved gold label is definition_scope_mismatch. Its claim that combining dropout and batch normalization reduces performance is supported by Paper 6, but it overgeneralizes this specific interaction into a contradiction of Paper 5's evidence that dropout can reduce overfitting when used as a regularizer. The abstract specifies dropout before batch normalization and tests particular architectures; the model missed that scope distinction. Full-paper evidence about placement and training conditions would help, motivating retrieval for Assignment 2.
The user approved the gold labels. The comparisons use abstracts, which give broad findings but omit experimental conditions and detailed evidence locations; this limits confident decisions about direct contradiction versus context. The saved uncertainty fields should be checked against full papers. Retrieval with citations is a useful Assignment 2 extension; specialized reviewer roles can be explored in Assignment 3.

## Reproducibility and tools
Runs used ollama / qwen2.5:3b in abstract_only mode. 9 of 9 pair/strategy experiments completed. Python, PyMuPDF, Pydantic, Ollama and AI coding assistance were used. Each output records model, UTC time, prompt version, input mode and text hash.
