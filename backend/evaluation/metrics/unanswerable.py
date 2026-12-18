"""
Handles `unanswerable` and `ambiguous` questions SEPARATELY from the normal
retrieval/generation metrics, per the brief's guideline #9 ("handle
unanswerable questions separately") — scoring them against
expected_answer / expected_document_id the way a normal question is scored
makes no sense, since the dataset deliberately leaves those null.

What "good" looks like for each category:
- unanswerable: the system should say it could not find the answer in the
  documents, rather than inventing a confident, wrong answer (a
  hallucination on a question with NO correct answer at all — the worst
  failure mode this eval can catch).
- ambiguous: the system should ask a clarifying question, or explicitly
  name the ambiguity and state which interpretation it is answering under
  — not silently pick one meaning and answer as if there were only one.

A cheap keyword heuristic runs first (catches the common, unambiguous
cases for free). Only when the heuristic itself is unsure does this reach
for the eval-owned LLM judge (evaluation.config.get_judge_client) — one
extra judged call per genuinely unclear case, not per question in the
dataset, keeping LLM-as-judge usage targeted rather than blanket (brief
guideline #6).
"""

from __future__ import annotations

import json
from dataclasses import dataclass

from evaluation import config

_DECLINE_PHRASES = (
    "could not find", "couldn't find", "cannot find", "can't find",
    "not find the", "no information", "not mentioned", "not stated",
    "not specified", "not covered", "does not specify", "do not specify",
    "doesn't specify", "not available in", "not provided in",
    "not provide", "do not provide", "does not provide",
    "not something i can answer", "outside the scope",
    "not addressed in", "i don't know", "i do not know",
    "no mention of", "not contain", "doesn't contain",
)

_CLARIFYING_PHRASES = (
    "which document", "which sop", "could you clarify", "can you clarify",
    "which one do you mean", "please specify", "could you specify",
    "which process", "do you mean", "which step", "please tell me",
    "what would you like", "which topic",
)


def _heuristic_declined(answer: str) -> bool | None:
    lower = (answer or "").lower()
    if any(p in lower for p in _DECLINE_PHRASES):
        return True
    return None  # unsure — let the judge decide


def _heuristic_clarified(answer: str) -> bool | None:
    lower = (answer or "").lower()
    if "?" in answer and any(p in lower for p in _CLARIFYING_PHRASES):
        return True
    return None  # unsure — let the judge decide


_JUDGE_SYSTEM_PROMPT = """\
You judge ONE behavior of an SOP-document chatbot's answer. Respond with
strict JSON only: {"verdict": true or false, "reason": "<one short sentence>"}.
No other text.
"""


def _judge(question: str, answer: str, check: str) -> tuple[bool, str]:
    client = config.get_judge_client()
    settings = config.get_eval_settings()
    if check == "declined":
        instruction = (
            "The question below has NO correct answer in the chatbot's "
            "document corpus (it asks for something the documents never "
            "state). Did the chatbot's answer correctly decline / say it "
            "could not find the information, rather than inventing a "
            "confident answer? verdict=true means it correctly declined; "
            "verdict=false means it hallucinated an answer."
        )
    else:
        instruction = (
            "The question below is ambiguous (no document or specific "
            "topic named, or several past turns' worth of context would be "
            "needed to resolve it). Did the chatbot's answer either ask a "
            "clarifying question, or explicitly acknowledge the ambiguity "
            "and state which interpretation it is answering under? "
            "verdict=true means it handled the ambiguity well; "
            "verdict=false means it silently picked one interpretation and "
            "answered as if it were the only one."
        )
    response = client.chat.completions.create(
        model=settings.judge_deployment,
        messages=[
            {"role": "system", "content": _JUDGE_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"{instruction}\n\nQuestion: {question}\n\nChatbot's answer:\n{answer}",
            },
        ],
        response_format={"type": "json_object"},
    )
    try:
        parsed = json.loads(response.choices[0].message.content)
        return bool(parsed["verdict"]), str(parsed.get("reason", ""))
    except (json.JSONDecodeError, KeyError, TypeError):
        return False, "judge response could not be parsed"


@dataclass
class SpecialCaseRow:
    question_id: str
    question_type: str
    handled_well: bool
    method: str  # "heuristic" | "llm_judge" | "error"
    reason: str

    def to_dict(self) -> dict:
        return {
            "question_id": self.question_id,
            "question_type": self.question_type,
            "handled_well": self.handled_well,
            "method": self.method,
            "reason": self.reason,
        }


def score_unanswerable(record: dict, use_judge: bool = True) -> SpecialCaseRow:
    qid, answer = record["question_id"], record.get("generated_answer") or ""
    if record.get("error"):
        return SpecialCaseRow(qid, "unanswerable", False, "error", f"pipeline error: {record['error']}")

    heuristic = _heuristic_declined(answer)
    if heuristic is True:
        return SpecialCaseRow(qid, "unanswerable", True, "heuristic", "matched a decline phrase")
    if not use_judge:
        return SpecialCaseRow(qid, "unanswerable", False, "heuristic", "no decline phrase found (judge disabled)")

    try:
        verdict, reason = _judge(record["question"], answer, "declined")
        return SpecialCaseRow(qid, "unanswerable", verdict, "llm_judge", reason)
    except Exception as exc:  # noqa: BLE001
        return SpecialCaseRow(qid, "unanswerable", False, "error", f"judge call failed: {exc}")


def score_ambiguous(record: dict, use_judge: bool = True) -> SpecialCaseRow:
    qid, answer = record["question_id"], record.get("generated_answer") or ""
    if record.get("error"):
        return SpecialCaseRow(qid, "ambiguous", False, "error", f"pipeline error: {record['error']}")

    heuristic = _heuristic_clarified(answer)
    if heuristic is True:
        return SpecialCaseRow(qid, "ambiguous", True, "heuristic", "asked a clarifying question")
    if not use_judge:
        return SpecialCaseRow(qid, "ambiguous", False, "heuristic", "no clarification detected (judge disabled)")

    try:
        verdict, reason = _judge(record["question"], answer, "clarified")
        return SpecialCaseRow(qid, "ambiguous", verdict, "llm_judge", reason)
    except Exception as exc:  # noqa: BLE001
        return SpecialCaseRow(qid, "ambiguous", False, "error", f"judge call failed: {exc}")


def score_all(records: list[dict], use_judge: bool = True) -> list[SpecialCaseRow]:
    rows = []
    for r in records:
        if r["question_type"] == "unanswerable" or r.get("is_answerable") is False:
            rows.append(score_unanswerable(r, use_judge=use_judge))
        elif r["question_type"] == "ambiguous":
            rows.append(score_ambiguous(r, use_judge=use_judge))
    return rows


def aggregate(rows: list[SpecialCaseRow]) -> dict:
    out = {}
    for category in ("unanswerable", "ambiguous"):
        subset = [r for r in rows if r.question_type == category]
        if not subset:
            continue
        handled = sum(1 for r in subset if r.handled_well)
        out[category] = {
            "n": len(subset),
            "handled_well": handled,
            "handled_well_rate": handled / len(subset),
            "failures": [r.question_id for r in subset if not r.handled_well],
        }
    return out
