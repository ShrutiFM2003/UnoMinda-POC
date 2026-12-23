"""
Pure page-level final-selection logic used by precision_best.py.

Groups retrieved sources by (document_code, page_number) and keeps only the
page-groups genuinely worth returning, to raise Context Precision (see
evaluation/metrics/retrieval.py: the fraction of retrieved (document_code,
page_number) pairs that match an expected one) without zeroing out Context
Recall (whether every expected document is present at all, by document_code
alone) for a document that this function would otherwise strip down to
nothing.

No I/O, no app.db / app.llm_config imports — operates only on the list it is
given.
"""

from __future__ import annotations

from app.services.retrieval_service import Source

# A page-group's score must be at least this fraction of the highest-scoring
# page-group's score to be kept (once max_pages, if given, isn't already the
# limiting factor). Below this ratio a page is judged a long-tail, unrelated
# result rather than a genuine second (or third, ...) relevant page.
_SCORE_CLIFF_RATIO = 0.35


def select_best_pages(
    sources: list[Source],
    question: str,
    *,
    max_pages: int | None = None,
) -> list[Source]:
    if not sources:
        return []

    # Documents that only ever surfaced one distinct page: that page is the
    # sole retrieved evidence for the whole document, so dropping it would
    # take that document's context_recall to 0 with nothing to fall back on.
    # Such documents are therefore excluded from trimming entirely.
    pages_by_document: dict[str, set[int]] = {}
    for s in sources:
        pages_by_document.setdefault(s.document_code, set()).add(s.page_number)
    single_page_documents = {doc for doc, pages in pages_by_document.items() if len(pages) == 1}

    groups: dict[tuple[str, int], list[Source]] = {}
    group_order: list[tuple[str, int]] = []
    for s in sources:
        key = (s.document_code, s.page_number)
        if key not in groups:
            groups[key] = []
            group_order.append(key)
        groups[key].append(s)

    group_scores = {key: max(s.score for s in members) for key, members in groups.items()}
    ranked_groups = sorted(group_order, key=lambda key: group_scores[key], reverse=True)

    top_score = group_scores[ranked_groups[0]]
    kept_keys: set[tuple[str, int]] = set()
    # Once the cap/cliff cuts off further multi-page trimming, keep scanning
    # (rather than stopping outright) so a single-page document ranked below
    # the cutoff is still found and kept by the safety rule below.
    cutoff_reached = False
    for i, key in enumerate(ranked_groups):
        document_code, _page = key
        if document_code in single_page_documents:
            kept_keys.add(key)
            continue
        if i == 0:
            kept_keys.add(key)
            continue
        if cutoff_reached:
            continue
        if max_pages is not None and len(kept_keys) >= max_pages:
            cutoff_reached = True
            continue
        if group_scores[key] < _SCORE_CLIFF_RATIO * top_score:
            cutoff_reached = True
            continue
        kept_keys.add(key)

    return [s for s in sources if (s.document_code, s.page_number) in kept_keys]
