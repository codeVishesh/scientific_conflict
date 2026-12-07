"""Mock the OpenAI SDK so this test never makes a network request."""
import json, sys, types
from src.llm.client import generate

def test_generate_uses_mocked_openai(monkeypatch):
    body={"pair_id":"pair1","strategy":"zero_shot","conflicting_claim":"claim","conflict_type":"methodological_disagreement","explanation":"explanation","paper_a_claim":"a","paper_b_claim":"b","supporting_evidence_a":"ea","supporting_evidence_b":"eb","uncertainties":[]}
    class Completions:
        def create(self, **kwargs):
            assert kwargs["response_format"]["type"]=="json_schema"
            return types.SimpleNamespace(choices=[types.SimpleNamespace(message=types.SimpleNamespace(content=json.dumps(body)))])
    class OpenAI:
        def __init__(self, **kwargs): self.chat=types.SimpleNamespace(completions=Completions())
    monkeypatch.setitem(sys.modules,"openai",types.SimpleNamespace(OpenAI=OpenAI))
    monkeypatch.setenv("OPENAI_API_KEY","test-key")
    monkeypatch.setenv("LLM_PROVIDER","openai")
    response,raw=generate("prompt","pair1","zero_shot")
    assert response.pair_id=="pair1" and json.loads(raw)["conflicting_claim"]=="claim"

def test_generate_uses_mocked_ollama(monkeypatch):
    body={"pair_id":"pair1","strategy":"zero_shot","conflicting_claim":"claim","conflict_type":"methodological_disagreement","explanation":"explanation","paper_a_claim":"a","paper_b_claim":"b","supporting_evidence_a":"ea","supporting_evidence_b":"eb","uncertainties":[]}
    class FakeResponse:
        def raise_for_status(self): pass
        def json(self): return {"message":{"content":json.dumps(body)}}
    def post(url,**kwargs):
        assert url.endswith("/api/chat") and kwargs["json"]["format"]["type"]=="object"
        return FakeResponse()
    monkeypatch.setattr("requests.post",post)
    monkeypatch.setenv("LLM_PROVIDER","ollama")
    response,raw=generate("prompt","pair1","zero_shot")
    assert response.pair_id=="pair1" and json.loads(raw)["conflicting_claim"]=="claim"
