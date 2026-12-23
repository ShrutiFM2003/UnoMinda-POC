"""
Answer-quality checks run AFTER a chat answer is generated, feeding into
chat_service.py's bounded validate-and-regenerate loop
(RagConfig.enable_validation_loop, off under the legacy profile — see
rag_config.py). Two layers:

1. Deterministic checks (`deterministic_checks`): citations that don't
   match any retrieved source, a step number repeated inside what reads
   as one sequence, and a step number mentioned in the answer that was
   never actually retrieved for this question — all regex/set-membership
   checks against the sources the model was actually given, no LLM call,
   so these are exact and reproducible.
2. An LLM verifier (`llm_verify`) for what a deterministic check can't
   catch: a claim the context doesn't support, or a fact the context
   contains that the answer left out.

`validate()` combines both and returns a `ValidationResult` chat_service.py
uses to decide whether to regenerate — never more than
RagConfig.max_regenerate_attempts times regardless of what it finds.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from app.services.retrieval_service import Source

# Mirrors chat_service._CITATION_RE exactly (same citation format the
# system prompt instructs the model to write) — duplicated rather than
# imported to keep this module usable without importing chat_service
# (which would create a circular import, since chat_service imports this
# module).
_CITATION_RE = re.compile(
    r"\(([A-Za-z0-9][A-Za-z0-9\- ]*?)\s+rev([\w.]+)(?:,\s*step\s*(\d+))?,\s*p\.(\d+)\)"
)

_STEP_MENTION_RE = re.compile(r"\bstep\s+(\d+)\b", flags=re.IGNORECASE)


def _strip_citations(answer: str) -> str:
    """Removes every citation parenthetical (e.g. "(SOP-0719 rev04, step
    5, p.1)") before step-number mentions are scanned, so a step narrated
    once in prose and then cited once in its own citation isn't
    double-counted as "mentioned twice" — the citation's own step number
    is already checked separately (and more precisely, per-page) by
    `_citation_issues`."""
    return _CITATION_RE.sub(" ", answer or "")


@dataclass
class ValidationResult:
    ok: bool
    issues: list[str] = field(default_factory=list)


def _citation_issues(answer: str, sources: list[Source]) -> list[str]:
    retrieved_keys = {(s.document_code, s.page_number) for s in sources}
    retrieved_steps: dict[tuple[str, int], set[int]] = {}
    for s in sources:
        if s.step_number is not None:
            retrieved_steps.setdefault((s.document_code, s.page_number), set()).add(s.step_number)

    issues: list[str] = []
    for code, _rev, step, page in _CITATION_RE.findall(answer or ""):
        key = (code.strip(), int(page))
        if key not in retrieved_keys:
            issues.append(f"Citation ({code.strip()} p.{page}) does not match any retrieved source for this question.")
            continue
        if step:
            known = retrieved_steps.get(key)
            if known and int(step) not in known:
                issues.append(
                    f"Citation names step {step} on {code.strip()} p.{page}, but that step "
                    "number was not among the sources retrieved for that page."
                )
    return issues


def _step_order_issues(answer: str) -> list[str]:
    """Flags a step number repeated in the answer's own step-sequence
    narration — a strong sign of a transcription error, not a legitimate
    reference to the same step from two different angles (which this
    check cannot distinguish, so it only flags, never auto-corrects)."""
    seen: set[int] = set()
    duplicates: set[int] = set()
    for match in _STEP_MENTION_RE.finditer(_strip_citations(answer)):
        n = int(match.group(1))
        if n in seen:
            duplicates.add(n)
        seen.add(n)
    if duplicates:
        return [
            f"Step number(s) {sorted(duplicates)} are mentioned more than once in a way that "
            "looks like the same step sequence — check for a duplicated or misnumbered step."
        ]
    return []


def _invented_step_issues(answer: str, sources: list[Source]) -> list[str]:
    retrieved_steps = {s.step_number for s in sources if s.step_number is not None}
    if not retrieved_steps:
        return []
    cited_steps = {int(m.group(1)) for m in _STEP_MENTION_RE.finditer(_strip_citations(answer))}
    invented = sorted(cited_steps - retrieved_steps)
    if invented:
        return [
            f"Step number(s) {invented} are mentioned in the answer but were never retrieved "
            "for this question — may be invented rather than drawn from the context."
        ]
    return []


def deterministic_checks(answer: str, sources: list[Source]) -> list[str]:
    return (
        _citation_issues(answer, sources)
        + _step_order_issues(answer)
        + _invented_step_issues(answer, sources)
    )


_VERIFIER_SYSTEM_PROMPT = """\
You verify one chatbot answer against the context it was given. You will
receive the question, the retrieved context passages, and the generated
answer. Respond with strict JSON only:

{"unsupported_claims": ["<short description of a specific claim the \
answer makes that the context does NOT support>", ...],
 "missing_info": ["<short description of a specific fact the context \
clearly states that directly answers the question, but the answer left \
out>", ...]}

Both lists are empty in the common case where the answer is fully
grounded and complete. Only list a claim as unsupported if it states a
specific fact, number, or name the context does not contain or
contradicts — not a reasonable synthesis or summary of what the context
says. Only list something as missing if the context directly answers a
part of the question that the answer skipped — not every tangential
detail the context happens to mention.
"""


def llm_verify(client, model: str, question: str, answer: str, sources: list[Source]) -> list[str]:
    """Never raises — a failed/unparseable verifier call degrades to "no
    additional issues found" rather than blocking the answer entirely."""
    context = "\n\n---\n\n".join(s.text for s in sources)[:40000]
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": _VERIFIER_SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": json.dumps(
                        {"question": question, "context": context, "answer": answer}, ensure_ascii=False
                    ),
                },
            ],
            response_format={"type": "json_object"},
        )
        parsed = json.loads(response.choices[0].message.content)
    except Exception:  # noqa: BLE001 - a bad verifier call must not block the answer
        return []

    issues = []
    for claim in parsed.get("unsupported_claims") or []:
        issues.append(f"Unsupported claim: {claim}")
    for fact in parsed.get("missing_info") or []:
        issues.append(f"Missing from answer: {fact}")
    return issues


def validate(
    question: str,
    answer: str,
    sources: list[Source],
    *,
    client=None,
    model: str | None = None,
    use_llm: bool = True,
) -> ValidationResult:
    issues = deterministic_checks(answer, sources)
    if use_llm and client is not None and model is not None:
        issues += llm_verify(client, model, question, answer, sources)
    return ValidationResult(ok=not issues, issues=issues)
