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
    # highest-scoring chunk so the frontend can link straight to it.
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
        if s.score >= doc["top_score"]:
            doc["top_score"] = s.score
            doc["top_page"] = s.page_number

    return {
        "answer": result.answer,
        "sources": sorted(documents.values(), key=lambda d: -d["top_score"]),
    }
