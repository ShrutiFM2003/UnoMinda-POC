from app.services.answer_validation_service import deterministic_checks, validate
from app.services.retrieval_service import Source


def _step_source(step_number, page_number=3, document_code="SOP-0719"):
    return Source(
        document_code=document_code,
        revision_number="A",
        chunk_type="step",
        step_number=step_number,
        page_number=page_number,
        text=f"step {step_number} text",
        score=1.0,
    )


def test_citation_matching_a_retrieved_source_has_no_issue():
    sources = [_step_source(5)]
    answer = "Do the task (SOP-0719 rev A, step 5, p.3)."
    assert deterministic_checks(answer, sources) == []


def test_citation_not_matching_any_retrieved_source_is_flagged():
    sources = [_step_source(5)]
    answer = "See (SOP-9999 revA, p.9) for details."
    issues = deterministic_checks(answer, sources)
    assert len(issues) == 1
    assert "does not match any retrieved source" in issues[0]


def test_repeated_step_mention_in_same_sequence_is_flagged():
    sources = [_step_source(5)]
    answer = "First perform step 5. Later, repeat step 5 again as part of the same sequence."
    issues = deterministic_checks(answer, sources)
    assert len(issues) == 1
    assert "more than once" in issues[0]


def test_step_never_retrieved_is_flagged_as_invented():
    sources = [_step_source(5)]
    answer = "Perform step 99 as described (SOP-0719 rev A, p.3)."
    issues = deterministic_checks(answer, sources)
    assert len(issues) == 1
    assert "never retrieved" in issues[0]


def test_clean_answer_passes_validation_without_llm():
    sources = [_step_source(5), _step_source(6)]
    answer = (
        "Perform the first part (SOP-0719 rev A, step 5, p.3) "
        "and then the second part (SOP-0719 rev A, step 6, p.3)."
    )
    result = validate("question", answer, sources, use_llm=False)
    assert result.ok is True
    assert result.issues == []
