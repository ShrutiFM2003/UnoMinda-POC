"""Request handling for the chat endpoint — called by routes/chat.py. Runs
retrieval + generation (app.services.chat_service) and collapses the raw
retrieved chunks down to one citation per source document for the
frontend's "documents referenced" footer.
"""

from fastapi import HTTPException

from app.services.chat_service import HistoryTurn, answer_question


def chat(question: str, history: list[HistoryTurn]) -> dict:
    try:
        result = answer_question(question, history)
    except Exception as e:
        raise HTTPException(502, f"Chat failed: {e}") from e

    # Collapse the (possibly many) retrieved chunks down to one entry per
    # source document — a citation should name which SOP backed the answer,
    # not list every chunk pulled from it. Keep the page of the
    # highest-scoring chunk so the frontend can link straight to it. A
    # document-scoped answer gives every chunk the same score (1.0, see
    # `_scoped_sources`), so ties are common — on a tie, prefer the earlier
    # page rather than whichever chunk happened to come last out of the DB,
    # since the earlier page is where the document's primary content (e.g.
    # the flow itself) actually starts.
    documents: dict[tuple[str, str], dict] = {}
    for s in result.sources:
        key = (s.document_code, s.revision_number)
        doc = documents.setdefault(
            key,
            {
                "document_code": s.document_code,
                "revision_number": s.revision_number,
                "chunk_count": 0,
                "top_score": s.score,
                "top_page": s.page_number,
            },
        )
        doc["chunk_count"] += 1
        if s.score > doc["top_score"]:
            doc["top_score"] = s.score
            doc["top_page"] = s.page_number
        elif s.score == doc["top_score"]:
            doc["top_page"] = min(doc["top_page"], s.page_number)

    return {
        "answer": result.answer,
        "sources": sorted(documents.values(), key=lambda d: -d["top_score"]),
    }
