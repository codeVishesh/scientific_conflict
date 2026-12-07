from src.data.pdf_extractor import extract_abstract, extract_relevant_sections

def test_abstract_extraction():
    text="Title\nAbstract\nThis paper studies a scientific question in detail.\nIntroduction\nMore text."
    assert "scientific question" in extract_abstract(text)

def test_missing_abstract_is_empty():
    assert extract_abstract("Title\nIntroduction\nNo abstract here.")==""

def test_unheaded_abstract_after_contribution_note():
    text="Title\nAuthor list\n★ Equal contributions\nWe investigate this study. " + "Evidence matters. " * 20 + "\n1. Introduction\nMore text."
    assert "We investigate this study" in extract_abstract(text)

def test_abstract_stops_before_numbered_introduction_and_contributions():
    text="Abstract\n" + "This is the abstract. " * 10 + "\n∗Equal contribution.\nContributions:\nAuthor details.\n1\nIntroduction and Motivation\nBody."
    abstract=extract_abstract(text)
    assert "Contributions" not in abstract
    assert "Introduction" not in abstract

def test_relevant_sections_empty_if_unrecognized():
    assert extract_relevant_sections("plain text without headings")==""
