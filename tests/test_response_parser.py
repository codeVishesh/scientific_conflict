import json, pytest
from src.llm.response_parser import parse_response

def valid(**changes):
    data={"pair_id":"x","strategy":"zero_shot","conflicting_claim":"claim","conflict_type":"methodological_disagreement","explanation":"why","paper_a_claim":"a","paper_b_claim":"b","supporting_evidence_a":"ea","supporting_evidence_b":"eb","uncertainties":[]}
    data.update(changes); return json.dumps(data)

def test_valid_response_parses(): assert parse_response(valid()).conflict_type=="methodological_disagreement"
def test_invalid_json_rejected():
    with pytest.raises(ValueError): parse_response("not json")
def test_invalid_conflict_type_rejected():
    with pytest.raises(Exception): parse_response(valid(conflict_type="made_up"))
