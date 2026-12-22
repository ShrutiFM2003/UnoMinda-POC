"""
Step 4 (custom half): generation-quality checks that Ragas doesn't give us
out of the box — Answer Correctness against the dataset's verified
expected_answer, Completeness, Hallucination Detection (specific flagged
claims, not just a score), and the workflow-specific checks (all steps
included, no missing steps, correct sequence, no unsupported extra steps).
Faithfulness and Answer Relevancy are scored separately in
generation_ragas.py (brief's recommended primary tool) — this module never
recomputes those, to keep the two kept visibly separate per guideline #7
("a high faithfulness score is never treated as proof of answer
correctness").

Citation Accuracy is scored DETERMINISTICALLY, not by LLM judge: every
inline citation in the generated answer is parsed, then checked against
what was actually retrieved for that question. A citation is "accurate"
only if its (document_code, page_number) really was retrieved, and if it
also names a step number, that step matches a retrieved source for that
page too (when this dataset tracks step numbers for that page at all) —
no judgment call involved, so this check is exact and reproducible.

Citations are parsed per parenthetical group, not per single
(step, page) pair: a dense answer can write several citations sharing one
document/revision inside one parenthetical, e.g. "(SOP-0705 rev09, step 1,
p.1; step 2, p.1; step 3, p.1)" — each "step N, p.M" segment inside is its
own citation to check. Confirmed live: an earlier version of this parser
only matched a citation ending exactly at its parenthetical's own closing
paren, so a 55-citation answer written in this grouped style scored
n_citations=1 (only the one citation that happened to stand alone),
making citation_accuracy look perfect while in fact verifying almost none
of what was cited.

One real LLM call happens per question here (not several) — a single
structured-JSON judge prompt covers correctness + completeness +
hallucination + (for workflow questions) step-sequence fidelity together,
since issuing 4 separate calls per question would roughly quadruple cost
across a 450+ question dataset for no accuracy benefit.
"""

from __future__ import annotations

import json
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

from evaluation import config

# Every parenthetical that looks like a citation group — e.g.
# "(SOP-0719 rev04, step 5, p.1)" or
# "(SOP-0705 rev09, step 1, p.1; step 2, p.1; step 3, p.1)". Non-citation
# parentheticals (asides, examples) simply fail _CITATION_PREFIX_RE below
# and are skipped.
_CITATION_PAREN_RE = re.compile(r"\(([^()]+)\)")
_CITATION_PREFIX_RE = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9\- ]*?)\s+rev([\w.]+)\s*,\s*(.+)$")
_CITATION_SEGMENT_RE = re.compile(r"(?:step\s*(\d+)\s*,\s*)?p\.(\d+)")

_MAX_CONTEXT_CHARS = 60000


def _parse_citations(answer: str) -> list[tuple[str, int | None, int]]:
    """(document_code, step_number_or_None, page_number) for every citation
    in the answer, including every "step N, p.M" segment inside a
    semicolon-grouped citation sharing one doc/rev prefix (see module
    docstring)."""
    out: list[tuple[str, int | None, int]] = []
    for paren in _CITATION_PAREN_RE.findall(answer or ""):
        prefix_match = _CITATION_PREFIX_RE.match(paren)
        if not prefix_match:
            continue
        code, _rev, rest = prefix_match.groups()
        for step, page in _CITATION_SEGMENT_RE.findall(rest):
            out.append((code.strip(), int(step) if step else None, int(page)))
    return out


def citation_accuracy(record: dict) -> dict:
    """Deterministic: fraction of inline citations in the generated answer
    that match a retrieved source for this question — (document_code,
    page_number) must have been retrieved, and a cited step number must
    match a retrieved source's step_number for that same page whenever
    this dataset tracks step numbers for that page at all (left unchecked
    when it doesn't, so non-step content isn't penalized for a distinction
    it doesn't carry)."""
    answer = record.get("generated_answer") or ""
    citations = _parse_citations(answer)
    if not citations:
        return {"n_citations": 0, "n_accurate": 0, "accuracy": None, "bad_citations": []}

    retrieved = record.get("retrieved_sources", [])
    retrieved_keys = {(s["document_code"], s["page_number"]) for s in retrieved}
    retrieved_steps: dict[tuple[str, int], set[int]] = {}
    for s in retrieved:
        if s.get("step_number") is not None:
            key = (s["document_code"], s["page_number"])
            retrieved_steps.setdefault(key, set()).add(s["step_number"])

    bad = []
    n_accurate = 0
    for code, step, page in citations:
        key = (code, page)
        known_steps = retrieved_steps.get(key)
        if key not in retrieved_keys or (step is not None and known_steps and step not in known_steps):
            bad.append((code, step, page))
        else:
            n_accurate += 1

    n = len(citations)
    return {
        "n_citations": n,
        "n_accurate": n_accurate,
        "accuracy": n_accurate / n,
        "bad_citations": [{"document_code": d, "step_number": s, "page_number": p} for d, s, p in bad],
    }


_JUDGE_SYSTEM_PROMPT = """\
You are a strict grader for an internal SOP-document chatbot. You will be
given: the question, the question's TYPE, the VERIFIED ground-truth
answer (taken directly from the source PDF by a human/agent review process
— treat it as correct), the retrieved context passages the chatbot had
available, and the chatbot's GENERATED answer. Grade the generated answer
against the ground truth. Respond with strict JSON only, matching this
shape exactly:

{
  "answer_correctness": <float 0.0-1.0>,
  "correctness_reasoning": "<one or two sentences>",
  "completeness": <float 0.0-1.0>,
  "completeness_reasoning": "<one or two sentences: does it cover every fact the ground truth covers, or only some?>",
  "hallucinated_claims": ["<a specific sentence/claim in the generated answer that is NOT supported by the ground truth or the retrieved context, verbatim or close to it>", ...],
  "workflow_sequence_ok": <true, false, or null if question_type is not "workflow">,
  "workflow_sequence_reasoning": "<null if not a workflow question, else: are all steps present, in the right order, with no invented extra steps?>"
}

Scoring guidance:
- answer_correctness: 1.0 only if every factual claim in the generated
  answer matches the ground truth; 0.0 if the core answer is wrong or
  contradicts the ground truth; partial credit for partially-right answers.
- completeness: 1.0 only if the generated answer includes every distinct
  fact the ground truth includes (not just the headline fact); score down
  for an answer that is correct as far as it goes but stops early.
- hallucinated_claims: an empty list in the common case where the answer
  has no unsupported claims. Only add an entry when the generated answer
  AFFIRMATIVELY STATES a SPECIFIC fact, number, date, or name that the
  ground truth and retrieved context do NOT support — phrase each entry as
  a short standalone description of the unsupported claim (e.g. "states the
  retention period is 5 years; ground truth says 3 years"), not a verbatim
  quoted sentence from the answer. Never list: the answer's inline source
  citations themselves (text like "(SOP-0501b rev04, step 2, p.1)" is a
  citation, not a claim); a correct restatement or correct inference
  phrased differently from the ground truth; or the answer's own prose
  summarizing what a document covers when that summary is accurate.
- hallucinated_claims is strictly about content the answer ADDS, never
  content it OMITS. A fact the ground truth includes but the generated
  answer leaves out is a completeness problem, already captured by the
  completeness score and completeness_reasoning — do not also add an
  entry like "omits X" or "misses the Y risk" to hallucinated_claims; that
  double-penalizes one gap as two different failures and makes the
  hallucination rate measure incompleteness instead of fabrication. Ask
  yourself, for each candidate entry: "did the answer say something, or
  fail to say something?" — only the former belongs here.
- Likewise, an answer that says "I could not find X" when X is in fact
  present in the retrieved context IS a hallucinated claim (a false claim
  of absence is still an affirmative, unsupported statement) — list it as
  one, e.g. "falsely states the annexure number could not be found; it is
  present in the retrieved context."
- Never let a well-formatted, confident-sounding answer substitute for
  actually checking its claims against the ground truth.
"""


def _build_context_blob(record: dict) -> str:
    """Every source the chatbot actually had in its prompt — never
    `cited_sources` (the narrower, post-hoc set the model happened to
    inline-cite). Confirmed live: for a long "explain the whole workflow"
    or "compare across documents" answer, the model draws on far more
    retrieved chunks than it individually cites, so judging hallucination
    against cited_sources alone flagged plenty of real, grounded claims as
    unsupported just because their chunk wasn't inline-cited — concentrated
    exactly in the question types with the sparsest citation-to-content
    ratio (workflow, multi_document), which is what gave those categories
    an implausibly high hallucination rate."""
    texts = [s.get("text", "") for s in record.get("retrieved_sources") or []]
    blob = "\n\n---\n\n".join(texts)
    return blob[:_MAX_CONTEXT_CHARS]


def judge_generation(record: dict) -> dict:
    """One combined LLM-judge call. Returns the parsed judge JSON, or an
    error dict with `_error` set if the call/parse failed (never raises —
    a bad individual judge call must not crash a 450-question batch run)."""
    client = config.get_judge_client()
    settings = config.get_eval_settings()

    payload = {
        "question": record["question"],
        "question_type": record["question_type"],
        "ground_truth_answer": record.get("expected_answer"),
        "retrieved_context": _build_context_blob(record),
        "generated_answer": record.get("generated_answer"),
    }

    try:
        response = client.chat.completions.create(
            model=settings.judge_deployment,
            messages=[
                {"role": "system", "content": _JUDGE_SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
            ],
            response_format={"type": "json_object"},
        )
        parsed = json.loads(response.choices[0].message.content)
        return parsed
    except Exception as exc:  # noqa: BLE001
        return {"_error": f"{type(exc).__name__}: {exc}"}


@dataclass
class GenerationScoreRow:
    question_id: str
    question_type: str
    applicable: bool
    answer_correctness: float | None = None
    correctness_reasoning: str | None = None
    completeness: float | None = None
    completeness_reasoning: str | None = None
    hallucinated_claims: list[str] = field(default_factory=list)
    workflow_sequence_ok: bool | None = None
    workflow_sequence_reasoning: str | None = None
    citation: dict = field(default_factory=dict)
    note: str | None = None

    def to_dict(self) -> dict:
        return {
            "question_id": self.question_id,
            "question_type": self.question_type,
            "applicable": self.applicable,
            "answer_correctness": self.answer_correctness,
            "correctness_reasoning": self.correctness_reasoning,
            "completeness": self.completeness,
            "completeness_reasoning": self.completeness_reasoning,
            "hallucinated_claims": self.hallucinated_claims,
            "workflow_sequence_ok": self.workflow_sequence_ok,
            "workflow_sequence_reasoning": self.workflow_sequence_reasoning,
            "citation": self.citation,
            "note": self.note,
        }


def score_record(record: dict) -> GenerationScoreRow:
    qid, qtype = record["question_id"], record["question_type"]
    citation = citation_accuracy(record)

    if record.get("error"):
        return GenerationScoreRow(qid, qtype, applicable=False, citation=citation, note=f"pipeline error: {record['error']}")

    # These two categories have no expected_answer to grade against by
    # design — scored entirely in metrics/unanswerable.py instead.
    if qtype in ("unanswerable", "ambiguous") or not record.get("is_answerable", True):
        return GenerationScoreRow(qid, qtype, applicable=False, citation=citation, note="scored in metrics/unanswerable.py instead")

    if not record.get("expected_answer"):
        return GenerationScoreRow(qid, qtype, applicable=False, citation=citation, note="no expected_answer in dataset row")

    judged = judge_generation(record)
    if "_error" in judged:
        return GenerationScoreRow(qid, qtype, applicable=False, citation=citation, note=f"judge call failed: {judged['_error']}")

    return GenerationScoreRow(
        qid, qtype, applicable=True,
        answer_correctness=judged.get("answer_correctness"),
        correctness_reasoning=judged.get("correctness_reasoning"),
        completeness=judged.get("completeness"),
        completeness_reasoning=judged.get("completeness_reasoning"),
        hallucinated_claims=judged.get("hallucinated_claims") or [],
        workflow_sequence_ok=judged.get("workflow_sequence_ok"),
        workflow_sequence_reasoning=judged.get("workflow_sequence_reasoning"),
        citation=citation,
    )


_MAX_CONCURRENCY = 12


def score_all(records: list[dict]) -> list[GenerationScoreRow]:
    """Each record's one judge call (judge_generation) is an independent,
    synchronous, blocking HTTP request with its own client instance — a
    plain sequential loop over 450+ records measured as a major, avoidable
    chunk of total scoring time with zero benefit (nothing here shares
    state across records). Bounded thread-pool concurrency cuts that
    wall-clock time while still capping how many requests hit Azure OpenAI
    at once, same rationale as generation_ragas.py's asyncio bound."""
    if len(records) <= 1:
        return [score_record(r) for r in records]
    with ThreadPoolExecutor(max_workers=_MAX_CONCURRENCY) as pool:
        return list(pool.map(score_record, records))


def aggregate(rows: list[GenerationScoreRow]) -> dict:
    applicable = [r for r in rows if r.applicable]
    n = len(applicable)
    out = {"n_total": len(rows), "n_applicable": n, "n_not_applicable": len(rows) - n}
    if n:
        out["answer_correctness_mean"] = sum(r.answer_correctness or 0 for r in applicable) / n
        out["completeness_mean"] = sum(r.completeness or 0 for r in applicable) / n
        out["hallucination_rate"] = sum(1 for r in applicable if r.hallucinated_claims) / n
        out["total_hallucinated_claims"] = sum(len(r.hallucinated_claims) for r in applicable)

    workflow_rows = [r for r in rows if r.question_type == "workflow" and r.workflow_sequence_ok is not None]
    if workflow_rows:
        ok = sum(1 for r in workflow_rows if r.workflow_sequence_ok)
        out["workflow_sequence_ok_rate"] = ok / len(workflow_rows)
        out["workflow_sequence_failures"] = [r.question_id for r in workflow_rows if not r.workflow_sequence_ok]

    cited_rows = [r for r in rows if r.citation.get("n_citations")]
    if cited_rows:
        out["citation_accuracy_mean"] = sum(r.citation["accuracy"] for r in cited_rows) / len(cited_rows)
        out["questions_with_bad_citations"] = [r.question_id for r in cited_rows if r.citation["bad_citations"]]

    return out
