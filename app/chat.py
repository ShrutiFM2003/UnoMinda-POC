"""
Grounded chat answers over the indexed SOP chunks (Approach Note section 4.4
"Answer generator": writes only from retrieved steps/cells, with citations).

Retrieval: embed the question, search FAISS, pull the matching chunks (and
their SOP/revision/step/page) from Postgres. Generation: the Azure OpenAI
chat deployment configured in app.llm_config writes an answer using only
that retrieved text — nothing from model memory — and every answer carries
its sources back to the caller.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app import db_models as m
from app.embeddings import embed_query
from app.flowchart import build_mermaid
from app.llm_config import get_client, get_settings
from app.vector_store import load_index, search

SYSTEM_PROMPT = """\
You are an SOP assistant. Answer the question using ONLY the numbered
context passages below — each is tagged with its SOP code, revision, step
number (if any) and source PDF page. Do not use any outside knowledge.

Cite every claim inline like (SOP-0719 rev04, step 5, p.1). If the context
does not contain the answer, say you could not find it in the indexed
documents — do not guess.

Earlier turns of this conversation may follow, for resolving references
like "that step" or "what about the rejection path" — use them only to
understand what the current question is asking about, not as a source of
facts; every factual claim must still come from the context passages above.

If the user asks for an overview, summary, or walkthrough of the document
as a whole (rather than a narrow question about one step or topic), the
context passages above cover the entire document — every workflow step,
risk, term, and customer requirement that was indexed. A real summary
always opens with the document's purpose — why this SOP exists and what
it governs — stated explicitly in its own short section before anything
else, even if that means inferring it from the scope/objective passages
in the context rather than quoting a single sentence verbatim. After the
purpose, condense the rest: touch on every workflow step from Start to
Finish (grouped into a few logical stages is fine, but none skipped), and
mention the risks, customer requirements, and key terms too if the context
includes them. Do not stop early just because the document is long.

You can call render_flowchart to show a diagram of the process flow (or a
focused part of it), built directly from the stored workflow data — not
from your own memory. Call it when the user asks to see/visualize the
flow, or when a multi-step sequence or decision branch would be clearer
as a diagram. Use the document_code and revision_number exactly as they
appear in the context tags. The diagram is displayed automatically — do
not write any Mermaid syntax yourself; just briefly describe in prose
what it covers (e.g. which steps/branches).
"""

# How many prior turns (user+assistant messages) to carry forward for
# follow-up questions. Capped to bound prompt size; this is a small,
# single-SOP corpus so a short rolling window is enough.
MAX_HISTORY_TURNS = 12

# Hard cap on tool-call round-trips per question, so a model that keeps
# calling the tool can't loop forever.
MAX_TOOL_ROUNDS = 3

FLOWCHART_TOOL = {
    "type": "function",
    "function": {
        "name": "render_flowchart",
        "description": (
            "Render a Mermaid flowchart diagram of an SOP's process flow, "
            "or a focused subset of it, from the authoritative stored "
            "workflow data (never from memory)."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "document_code": {"type": "string", "description": 'e.g. "SOP-0719"'},
                "revision_number": {"type": "string", "description": 'e.g. "04"'},
                "step_numbers": {
                    "type": "array",
                    "items": {"type": "integer"},
                    "description": (
                        "Optional: specific step numbers to focus the diagram on. "
                        "Omit to render the full flow."
                    ),
                },
            },
            "required": ["document_code", "revision_number"],
        },
    },
}


@dataclass
class HistoryTurn:
    role: str  # "user" | "assistant"
    content: str


@dataclass
class Source:
    document_code: str
    revision_number: str
    chunk_type: str
    step_number: int | None
    page_number: int
    text: str
    score: float


@dataclass
class ChatAnswer:
    answer: str
    sources: list[Source]


def _source_from_chunk(chunk: m.DocumentChunk, score: float) -> Source:
    version = chunk.document_version
    return Source(
        document_code=version.document.code,
        revision_number=version.revision_number,
        chunk_type=chunk.chunk_type,
        step_number=chunk.ref_step_number,
        page_number=chunk.page_number,
        text=chunk.text,
        score=score,
    )


def _fetch_sources(session: Session, hits: list[tuple[int, float]]) -> list[Source]:
    sources = []
    for chunk_id, score in hits:
        chunk = session.get(m.DocumentChunk, chunk_id)
        if chunk is None:
            continue
        sources.append(_source_from_chunk(chunk, score))
    return sources


def _build_context(sources: list[Source]) -> str:
    blocks = []
    for i, s in enumerate(sources, start=1):
        tag = f"{s.document_code} rev{s.revision_number}"
        if s.step_number is not None:
            tag += f", step {s.step_number}"
        tag += f", p.{s.page_number}"
        blocks.append(f"[{i}] ({tag})\n{s.text}")
    return "\n\n".join(blocks)


def _run_tool_call(tool_call, diagrams: list[str]) -> str:
    """Runs the tool and returns the message to feed back to the model.
    The actual Mermaid source is kept out of that message — it's stashed
    in `diagrams` and appended to the answer by the caller once the model
    is done, so the diagram's formatting never depends on the model
    choosing to reproduce it correctly."""
    if tool_call.function.name != "render_flowchart":
        return f"Error: unknown tool {tool_call.function.name!r}"

    try:
        args = json.loads(tool_call.function.arguments or "{}")
    except json.JSONDecodeError:
        return "Error: could not parse tool arguments"

    document_code = args.get("document_code")
    revision_number = args.get("revision_number")
    if not document_code or not revision_number:
        return "Error: document_code and revision_number are required"

    from app.db import get_session

    session = get_session()
    try:
        mermaid = build_mermaid(session, document_code, revision_number, args.get("step_numbers"))
    finally:
        session.close()

    diagrams.append(mermaid)
    return (
        "Flowchart rendered successfully. It will be shown to the user "
        "automatically below your answer — do not reproduce it or write "
        "any Mermaid syntax yourself. Just briefly describe in your own "
        "words what it covers."
    )


def answer_question(question: str, history: list[HistoryTurn] | None = None) -> ChatAnswer:
    index = load_index()
    if index is None or index.ntotal == 0:
        return ChatAnswer(
            answer="No documents have been indexed yet — upload an SOP first.",
            sources=[],
        )

    # Rank every indexed chunk rather than truncating to a fixed top-k: at
    # this corpus size (one SOP's worth of chunks) there's no cost to always
    # giving the model the full picture, and the ranking still lets the most
    # relevant chunks surface first for citation purposes.
    query_vector = embed_query(question)
    hits = search(index, query_vector, top_k=index.ntotal)

    from app.db import get_session

    session = get_session()
    try:
        sources = _fetch_sources(session, hits)
    finally:
        session.close()

    if not sources:
        return ChatAnswer(answer="I could not find anything relevant in the indexed documents.", sources=[])

    context = _build_context(sources)
    settings = get_settings()
    client = get_client()

    kwargs = {}
    if settings.reasoning_effort:
        kwargs["reasoning_effort"] = settings.reasoning_effort

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for turn in (history or [])[-MAX_HISTORY_TURNS:]:
        messages.append({"role": turn.role, "content": turn.content})
    messages.append(
        {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}
    )

    response = client.chat.completions.create(
        model=settings.chat_deployment,
        messages=messages,
        tools=[FLOWCHART_TOOL],
        **kwargs,
    )

    diagrams: list[str] = []
    for _ in range(MAX_TOOL_ROUNDS):
        message = response.choices[0].message
        if not message.tool_calls:
            break

        messages.append(
            {
                "role": "assistant",
                "content": message.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                    }
                    for tc in message.tool_calls
                ],
            }
        )
        for tc in message.tool_calls:
            messages.append(
                {"role": "tool", "tool_call_id": tc.id, "content": _run_tool_call(tc, diagrams)}
            )

        response = client.chat.completions.create(
            model=settings.chat_deployment,
            messages=messages,
            tools=[FLOWCHART_TOOL],
            **kwargs,
        )

    answer = response.choices[0].message.content or ""
    for mermaid in diagrams:
        answer += f"\n\n```mermaid\n{mermaid}\n```"

    return ChatAnswer(answer=answer, sources=sources)
