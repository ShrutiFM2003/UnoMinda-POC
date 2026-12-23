from app.services.retrieval_service import (
    Source,
    dedupe_sources,
    filter_allowed,
    full_section_chunk_types,
    is_broad_question,
    is_whole_document_request,
    mentioned_document_codes,
)


def _source(document_code="SOP-0719", step_number=1, page_number=3, score=0.9):
    return Source(
        document_code=document_code,
        revision_number="A",
        chunk_type="step",
        step_number=step_number,
        page_number=page_number,
        text="text",
        score=score,
    )


# --------------------------------------------------------- code matching --

def test_leading_zero_in_code_matches_question_without_it():
    assert mentioned_document_codes("question about sop 719", ["SOP-0719"]) == ["SOP-0719"]


def test_code_with_leading_zero_matches_question_dropping_it():
    assert mentioned_document_codes("see SOP-711 for details", ["SOP-0711"]) == ["SOP-0711"]


def test_code_without_leading_zero_matches_question_adding_one():
    # Bidirectional: a stored code with NO leading zero (e.g. "SOP-711")
    # must still be recognized when a question adds one ("SOP-0711").
    assert mentioned_document_codes("see SOP-0711 for details", ["SOP-711"]) == ["SOP-711"]


def test_code_not_mentioned_returns_empty_list():
    assert mentioned_document_codes("a totally unrelated question", ["SOP-0719"]) == []


# ---------------------------------------------------------------- dedupe --

def test_dedupe_keeps_one_of_fully_identical_sources():
    a = _source(score=0.9)
    b = _source(score=0.9)
    result = dedupe_sources([a, b])
    assert result == [a]


def test_dedupe_treats_sources_differing_only_in_score_as_same_identity():
    first = _source(score=0.9)
    second = _source(score=0.5)
    result = dedupe_sources([first, second])
    assert len(result) == 1
    assert result[0] is first


# ----------------------------------------------------------- filter_allowed --

def test_filter_allowed_is_noop_when_none():
    sources = [_source(document_code="SOP-0719"), _source(document_code="SOP-0501b")]
    assert filter_allowed(sources, None) == sources


def test_filter_allowed_drops_sources_outside_allow_list():
    allowed = _source(document_code="SOP-0719")
    disallowed = _source(document_code="SOP-0501b")
    result = filter_allowed([allowed, disallowed], frozenset({"SOP-0719"}))
    assert result == [allowed]


# ------------------------------------------------------- broad questions --

def test_broad_question_detected():
    assert is_broad_question("Please list all the risks in this document") is True


def test_narrow_question_not_broad():
    assert is_broad_question("What is the revision number of this document?") is False


# ------------------------------------------------------- whole document --

def test_whole_document_request_detected():
    assert is_whole_document_request("Can you summarize this document?") is True


def test_narrow_question_not_whole_document_request():
    assert is_whole_document_request("What is step 3?") is False


# --------------------------------------------------- full section chunks --

def test_full_section_chunk_types_for_risk_matrix():
    assert full_section_chunk_types("Show me the risk matrix") == ("risk", "opportunity")


def test_full_section_chunk_types_none_for_unrelated_question():
    assert full_section_chunk_types("What is the approval date?") is None
