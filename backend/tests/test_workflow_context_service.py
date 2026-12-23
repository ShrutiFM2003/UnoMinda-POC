from types import SimpleNamespace

from app.services.workflow_context_service import build_workflow_overview, is_workflow_question


def _step(step_number, step_type="activity"):
    return SimpleNamespace(step_number=step_number, step_type=step_type)


def _workflow(step_numbers):
    return SimpleNamespace(steps=[_step(n) for n in step_numbers])


# ------------------------------------------------------- is_workflow_question --

def test_lone_mention_of_step_is_not_a_workflow_question():
    assert is_workflow_question("Is there a step for X in the risk matrix?") is False


def test_what_are_the_steps_is_a_workflow_question():
    assert is_workflow_question("What are the steps for this escalation?") is True


def test_steps_involved_is_a_workflow_question():
    assert is_workflow_question("What steps are involved in approval?") is True


def test_step_by_step_is_a_workflow_question():
    assert is_workflow_question("Explain this process step by step") is True


def test_process_flow_is_a_workflow_question():
    assert is_workflow_question("Describe the process flow for onboarding") is True


def test_start_to_finish_is_a_workflow_question():
    assert is_workflow_question("Walk me through this start to finish") is True


# ------------------------------------------------------- build_workflow_overview --

def test_overview_with_no_gaps_or_duplicates_has_no_notes():
    overview = build_workflow_overview(_workflow([1, 2, 3]))
    assert overview is not None
    assert "Note:" not in overview


def test_overview_flags_duplicate_step_and_gap():
    overview = build_workflow_overview(_workflow([1, 2, 2, 4]))
    assert overview is not None
    assert "step number(s) 2" in overview
    assert "step number(s) 3" in overview


def test_overview_is_none_with_no_numbered_steps():
    assert build_workflow_overview(_workflow([])) is None
