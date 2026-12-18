import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import prose  # noqa: E402


def test_words_lowercases_and_ignores_punctuation():
    assert prose.words("Restart the Worker, now.") == ["restart", "the", "worker", "now"]


def test_word_count():
    assert prose.word_count("one two three") == 3


def test_split_sentences():
    assert prose.split_sentences("First. Second! Third?") == ["First.", "Second!", "Third?"]


def test_split_empty():
    assert prose.split_sentences("   ") == []


def test_long_sentences_flags_over_limit():
    text = "One two three four. Five six seven eight nine."
    flagged = prose.long_sentences(text, limit=4)
    assert flagged == [("Five six seven eight nine.", 5)]


def test_long_sentences_respects_limit():
    assert prose.long_sentences("One two three.", limit=3) == []


def test_long_sentences_rejects_bad_limit():
    with pytest.raises(ValueError):
        prose.long_sentences("Hello.", limit=0)


def test_passive_detects_was_plus_participle():
    assert "was written" in prose.passive_phrases("The document was written by the team.")


def test_passive_detects_irregular():
    assert "were sent" in prose.passive_phrases("Three emails were sent.")


def test_passive_ignores_active():
    assert prose.passive_phrases("The team wrote the document.") == []


def test_passive_ignores_be_without_participle():
    assert prose.passive_phrases("The service is healthy.") == []


def test_jargon_hits_case_insensitive():
    assert prose.jargon_hits("We should leverage the synergy.", ["leverage", "synergy"]) == ["leverage", "synergy"]


def test_jargon_hits_whole_words_only():
    assert prose.jargon_hits("The lever was pulled.", ["lever age"]) == []


def test_jargon_rejects_bad_terms():
    with pytest.raises(ValueError):
        prose.jargon_hits("text", "leverage")


def test_undefined_acronym_expansion_form():
    text = "The Forward Deployed Engineer (FDE) writes it."
    assert "FDE" not in prose.undefined_acronyms(text)


def test_undefined_acronym_parenthetical_form():
    assert "SLO" not in prose.undefined_acronyms("We set an SLO (service level objective).")


def test_undefined_acronym_common_is_ignored():
    assert prose.undefined_acronyms("Call the API over HTTPS.") == []


def test_undefined_acronym_flags_unknown():
    assert prose.undefined_acronyms("The RAG pipeline failed.") == ["RAG"]


def test_lint_clean_document():
    result = prose.lint("Run the command. Check the output.")
    assert result["clean"] is True
    assert result["words"] == 6


def test_lint_reports_each_problem():
    result = prose.lint("The write was done by the RAG service, which is very slow and does many things for every single request across the entire platform.")
    assert result["clean"] is False
    assert "RAG" in result["undefined_acronyms"]
    assert result["passive"]
    assert result["long_sentences"]


def test_lint_rejects_non_string():
    with pytest.raises(ValueError):
        prose.lint(42)
