import json
from pathlib import Path
import pytest
from src.data.paper_loader import pair_files, load_pair, get_paper_text
from src.data.metadata_validator import PairInput

def test_all_pair_metadata_loads():
    pairs=[load_pair(p) for p in pair_files()]
    assert len(pairs)==3
    assert all(p.gold_label.review_status=="manually_reviewed" for p in pairs)

def test_invalid_metadata_is_rejected(tmp_path):
    path=tmp_path/"bad.json"; path.write_text("{}")
    with pytest.raises(Exception): load_pair(path)

def test_missing_manual_excerpt_is_reported():
    pair=load_pair(pair_files()[0])
    with pytest.raises(ValueError,match="Manual excerpt missing"):
        get_paper_text(pair.paper_a,"manual_excerpt")
