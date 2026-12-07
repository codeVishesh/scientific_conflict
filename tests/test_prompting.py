from src.data.paper_loader import pair_files, load_pair
from src.prompting.prompt_manager import build_prompt

def test_prompts_share_identical_paper_text():
    pair=load_pair(pair_files()[0]); a="paper A fixed excerpt"; b="paper B fixed excerpt"
    prompts=[build_prompt(pair,a,b,s) for s in ("zero_shot","few_shot","comparative")]
    assert all(a in p and b in p for p in prompts)
    assert all(pair.gold_label.conflicting_claim not in p for p in prompts)
    assert len({a+b for _ in prompts})==1
