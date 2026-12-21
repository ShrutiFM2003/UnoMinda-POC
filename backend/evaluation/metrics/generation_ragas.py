"""
Step 4 (Ragas half): Faithfulness and Answer Relevancy, scored with Ragas
(ragas==0.4.4, pinned in evaluation/requirements-eval.txt) — the brief's
recommended primary tool for generation metrics.

- Faithfulness: does every claim in the generated answer follow from the
  retrieved context it was given? This is a GROUNDING check only — per the
  brief's guideline #7, a high faithfulness score is NEVER treated here (or
  anywhere else in this package) as proof the answer is actually correct.
  An answer can be perfectly faithful to irrelevant or wrong context and
  still be a wrong answer; that's why answer_correctness is scored
  separately, against the verified ground truth, in generation_custom.py.
- Answer Relevancy: does the generated answer actually address the
  question asked (as opposed to being faithful but off-topic)?

Both metrics need an LLM (and Answer Relevancy an embedding model too) to
judge with — built from the eval-owned client in evaluation.config, never
app.llm_config.get_client(), so this stays fully independent of the
production app's own client lifecycle.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass

from evaluation import config

_MAX_CONTEXT_CHARS_PER_CHUNK = 4000


def _build_llm():
    from ragas.llms import llm_factory

    settings = config.get_eval_settings()
    client = config.get_async_judge_client()
    return llm_factory(model=settings.judge_deployment, provider="openai", client=client)


def _build_embeddings():
    from ragas.embeddings import OpenAIEmbeddings

    settings = config.get_eval_settings()
    client = config.get_async_judge_client()
    return OpenAIEmbeddings(client=client, model=settings.embedding_deployment)


def _contexts_for(record: dict) -> list[str]:
    sources = record.get("cited_sources") or record.get("retrieved_sources") or []
    return [s.get("text", "")[:_MAX_CONTEXT_CHARS_PER_CHUNK] for s in sources if s.get("text")]


@dataclass
class RagasScoreRow:
    question_id: str
    question_type: str
    applicable: bool
    faithfulness: float | None = None
    answer_relevancy: float | None = None
    note: str | None = None

    def to_dict(self) -> dict:
        return {
            "question_id": self.question_id,
            "question_type": self.question_type,
            "applicable": self.applicable,
            "faithfulness": self.faithfulness,
            "answer_relevancy": self.answer_relevancy,
            "note": self.note,
        }


async def _score_one_async(record: dict, faithfulness_metric, relevancy_metric) -> RagasScoreRow:
    qid, qtype = record["question_id"], record["question_type"]

    if record.get("error"):
        return RagasScoreRow(qid, qtype, applicable=False, note=f"pipeline error: {record['error']}")
    if qtype in ("unanswerable", "ambiguous") or not record.get("is_answerable", True):
        return RagasScoreRow(qid, qtype, applicable=False, note="scored in metrics/unanswerable.py instead")

    answer = record.get("generated_answer") or ""
    contexts = _contexts_for(record)
    if not answer or not contexts:
        return RagasScoreRow(qid, qtype, applicable=False, note="no generated answer or no retrieved context to score against")

    try:
        faithfulness_result = await faithfulness_metric.ascore(
            user_input=record["question"], response=answer, retrieved_contexts=contexts
        )
        relevancy_result = await relevancy_metric.ascore(user_input=record["question"], response=answer)
        return RagasScoreRow(
            qid, qtype, applicable=True,
            faithfulness=faithfulness_result.value,
            answer_relevancy=relevancy_result.value,
        )
    except Exception as exc:  # noqa: BLE001 - one bad ragas call must not kill a 450-question batch
        return RagasScoreRow(qid, qtype, applicable=False, note=f"ragas scoring failed: {type(exc).__name__}: {exc}")


# A fully sequential `await` loop over ~450 questions (each needing a
# faithfulness LLM call AND an answer-relevancy LLM+embedding call) measured
# well over an hour wall-clock with zero progress visibility in between —
# bounded concurrency here cuts that dramatically while still capping
# how many requests hit Azure OpenAI at once (unbounded gather() risked
# 429s steamrolling the whole batch instead of a few individual rows).
_MAX_CONCURRENCY = 16


def score_all(records: list[dict]) -> list[RagasScoreRow]:
    from ragas.metrics.collections import AnswerRelevancy, Faithfulness

    llm = _build_llm()
    embeddings = _build_embeddings()
    faithfulness_metric = Faithfulness(llm=llm)
    relevancy_metric = AnswerRelevancy(llm=llm, embeddings=embeddings)

    async def _run_all():
        semaphore = asyncio.Semaphore(_MAX_CONCURRENCY)

        async def _bounded(record: dict) -> RagasScoreRow:
            async with semaphore:
                return await _score_one_async(record, faithfulness_metric, relevancy_metric)

        return await asyncio.gather(*(_bounded(r) for r in records))

    return asyncio.run(_run_all())


def aggregate(rows: list[RagasScoreRow]) -> dict:
    applicable = [r for r in rows if r.applicable]
    n = len(applicable)
    out = {"n_total": len(rows), "n_applicable": n, "n_not_applicable": len(rows) - n}
    if n:
        out["faithfulness_mean"] = sum(r.faithfulness or 0 for r in applicable) / n
        out["answer_relevancy_mean"] = sum(r.answer_relevancy or 0 for r in applicable) / n
    return out
