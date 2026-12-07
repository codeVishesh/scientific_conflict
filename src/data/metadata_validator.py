"""Pydantic schemas used for input and model-response validation."""
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict

ConflictType = Literal["contradictory_results", "methodological_disagreement", "replication_failure", "definition_scope_mismatch", "effect_size_disagreement", "outdated_information"]

class PaperMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str
    authors: str
    year: int
    doi_or_url: str
    pdf_path: str
    manual_excerpt: str = ""

class ModelResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pair_id: str
    strategy: Literal["zero_shot", "few_shot", "comparative"]
    conflicting_claim: str
    conflict_type: ConflictType
    explanation: str
    paper_a_claim: str
    paper_b_claim: str
    supporting_evidence_a: str
    supporting_evidence_b: str
    uncertainties: list[str]

class GoldLabel(BaseModel):
    model_config = ConfigDict(extra="forbid")
    conflicting_claim: str
    conflict_type: ConflictType
    evidence_a: str
    evidence_b: str
    explanation: str
    review_status: Literal["pending_manual_review", "manually_reviewed"]

class PairInput(BaseModel):
    pair_id: str
    domain: str
    research_question: str
    paper_a: PaperMetadata
    paper_b: PaperMetadata
    gold_label: GoldLabel
