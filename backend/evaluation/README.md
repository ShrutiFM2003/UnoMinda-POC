# RAG Evaluation Framework

An automated evaluation framework for the UnoMinda SOP Assistant RAG
application (`app/`). Lives entirely under `evaluation/`, separate from the
production app.

## Design principles

1. **Never edit `app/` or `ingestion/`.** This package only ever *imports*
   from `app` (e.g. `app.chat.answer_question`). Timing/token-usage capture
   is done by swapping function references in `app.chat`'s already-imported
   module namespace at runtime (`evaluation/capture/instrumented_client.py`)
   and restoring them afterward — no source file under `app/` is ever
   written to, and nothing persists after a `with capture():` block exits.
2. **Ground truth comes from the source PDFs, never from the app's own
   database/extraction output.** Every `expected_answer` /
   `expected_context` in `evaluation/dataset/questions.json` was read
   directly from the original SOP PDFs in `uploads/`. Scoring the pipeline
   against its own extracted `document_chunks` would validate it against
   itself and hide real extraction/chunking bugs — this was an explicit,
   early correction in how this framework was built.
3. **The dataset is reusable/configurable, independent of the RAG
   implementation.** `evaluation/dataset/schema.py` defines the question
   shape; nothing in the dataset depends on FAISS, a specific embedding
   model, or a specific chat deployment, so the dataset survives a
   vector-DB/embedding-model/LLM swap.
4. **Faithfulness is never treated as proof of correctness, and a high
   retrieval score is never treated as proof the final answer is right.**
   These are deliberately separate, independently reported metrics (see
   below) — `generation_ragas.py` (faithfulness) vs.
   `generation_custom.py` (answer_correctness against the verified ground
   truth) vs. `retrieval.py` (retrieval quality). A reviewer should never
   collapse these into one blended score.
5. **LLM-as-judge is used only where a deterministic check isn't possible**
   (answer correctness/completeness, hallucination flagging, unanswerable/
   ambiguous handling, workflow-sequence fidelity), and its own judgments
   should be spot-checked, not taken as ground truth — see "Known
   limitations" below. Citation accuracy, by contrast, is scored
   **deterministically** (regex-parsed citations checked against what was
   actually retrieved), not judged.
6. **Unanswerable and ambiguous questions are scored separately**
   (`evaluation/metrics/unanswerable.py`), never folded into the normal
   retrieval/generation metrics, since there is no "correct document" or
   "correct answer" to compare against for either category.

## Security / access-control evaluation (Step 5 of the original brief)

**Not applicable.** The application has no authentication, user, or role
layer at all (confirmed by inspecting `app/main.py` and `app/db_models.py`
— there is no `User`/`Role`/`Permission` table or any auth middleware).
Every request currently has the same, unrestricted access to every
document. This framework cannot test unauthorized-access prevention, RBAC,
cross-user isolation, or document-level permissions because none of those
concepts exist in the app yet — this is a product gap, not a testing gap,
and it is called out explicitly in every generated report rather than
silently skipped.

## Layout

```
evaluation/
  config.py                   eval-owned settings, Azure clients, cost constants
  dataset/
    schema.py                 EvalQuestion / EvalDataset Pydantic models (8 question types)
    questions.json            452 questions, all 10 SOP documents, hand-verified ground truth
    build_dataset.py          validates questions.json against the schema + prints coverage
    additions/                per-document draft files from the dataset-authoring pass (audit trail)
  capture/
    instrumented_client.py    times retrieval vs. generation + captures tokens, without editing app/
    run_rag.py                Step 2: executes the dataset against app.chat.answer_question
  metrics/
    retrieval.py              Step 3: Context Precision/Recall, Hit Rate@K, MRR (deterministic)
    generation_ragas.py        Step 4a: Faithfulness, Answer Relevancy (Ragas)
    generation_custom.py       Step 4b: Answer Correctness, Completeness, Hallucination flags,
                               Citation Accuracy (deterministic), workflow step-sequence check
    unanswerable.py            unanswerable/ambiguous handling, scored separately
  performance.py               Step 6: latency/token/cost/error-rate stats
  failures.py                  Step 7(C): rule-based failure classification + report rows
  runner.py                    orchestrates Steps 3/4/6/7(C) over one captured run
  storage.py                   Step 8: per-run storage + append-only history.json
  report.py                    Step 7: report.md + dashboard.html (Chart.js, local file)
  compare.py                   Step 8: diff two runs' headline metrics
  cli.py                       single entrypoint over all of the above
  requirements-eval.txt        ragas==0.4.4, langchain-openai==1.8.10, pandas==3.1.2
  runs/
    history.json               append-only log of every scored run's headline metrics
    <run_id>/
      run_metadata.json         config snapshot, dataset hash, question count
      raw_results.jsonl         Step 2 output, one line per question (resumable)
      scored_results.json       per-question metric rows (Steps 3/4)
      summary.json              aggregates + failure rows (what report.py reads)
      report.md                 human-readable Step 7 report
      dashboard.html            visual Step 7 dashboard — open directly in a browser
```

## Setup

```bash
# from the project venv (the one app/ itself uses)
pip install -r evaluation/requirements-eval.txt
```

Needs the same `.env` the production app uses (`AZURE_OPENAI_*`,
`DATABASE_URL`) — `evaluation/config.py` loads it from the project root.
Optional cost-estimation env vars (all default to 0, i.e. cost reported as
$0 unless set): `EVAL_PROMPT_COST_PER_1K`, `EVAL_COMPLETION_COST_PER_1K`,
`EVAL_EMBEDDING_COST_PER_1K` (USD per 1,000 tokens, your actual Azure
contract rate). Optional `EVAL_JUDGE_DEPLOYMENT` to point the LLM-judge
calls at a different/stronger deployment than the app's own chat model.

## Usage

```bash
# 1. sanity-check the dataset
python -m evaluation.cli validate-dataset

# 2. execute it against the real pipeline (Step 2) — resumable, writes incrementally
python -m evaluation.cli run --run-id my_run
python -m evaluation.cli run --run-id my_run --resume      # continue after an interruption
python -m evaluation.cli run --limit 10                    # smoke test on a new run_id

# 3. score the captured results (Steps 3/4/6/7C)
python -m evaluation.cli score --run-id my_run
python -m evaluation.cli score --run-id my_run --skip-judge   # fast, free: retrieval + perf only

# 4. build the human-readable report + dashboard (Step 7)
python -m evaluation.cli report --run-id my_run
# -> evaluation/runs/my_run/report.md
# -> evaluation/runs/my_run/dashboard.html   (open in a browser)

# 5. regression-test against a previous run (Step 8)
python -m evaluation.cli list-runs
python -m evaluation.cli compare --baseline run_A --candidate run_B
```

Re-scoring (`score`) is intentionally decoupled from execution (`run`):
tuning a judge prompt or a failure-classification threshold doesn't
require paying to re-run all 452 questions against Azure OpenAI again —
only `score` needs to be re-run against the same `raw_results.jsonl`.

## Known limitations (read before trusting a number blindly)

- **Retrieval metrics use a deterministic ground-truth match**
  (`document_code`, `page_number`), not Ragas's own LLM-judged context
  precision/recall. This was a deliberate choice (a verified doc/page match
  is a stronger signal than an LLM's opinion of "was this chunk
  relevant"), but it means a chunk can score as "irrelevant" even if it's
  genuinely useful background the dataset's ground truth didn't happen to
  cite.
- **"Scoped" vs. "corpus" retrieval mode must be read separately.** When a
  question names a document, `app.chat.answer_question` fetches that
  document's ENTIRE chunk set (no ranking) — Hit Rate@K and MRR are close
  to meaningless there by construction. `retrieval.aggregate()` reports
  `by_mode.scoped` / `by_mode.corpus` split out for exactly this reason;
  don't just read the blended headline number for those two metrics.
- **Hallucination flags are LLM-judged and can be noisy**, especially a
  single flagged claim on an otherwise mostly-correct, longer answer — the
  judge sometimes flags true, context-supported elaboration as
  "unsupported" when it isn't verbatim in the (intentionally concise)
  `expected_answer` ground truth. Treat a high `hallucination_rate` with
  *multiple* flagged claims per question as a much stronger signal than an
  isolated single-claim flag; spot-check before acting on either.
- **Failure-category classification (`failures.py`) is rule-based, not
  LLM-judged**, which makes it reproducible but also means the category
  boundaries are this framework's own thresholds (see the constants at the
  top of `failures.py`), not an objective standard. `possible_reason` and
  `suggested_improvement` are a starting hypothesis for a human to check,
  not a verdict.
- **210 of 452 dataset rows still carry `needs_human_verification: true`**
  — mostly facts sourced from a visually jumbled multi-column table
  extraction, or multi-row synthesized summaries. Every row's ground truth
  went through at least one independent PDF read (and for the ~340
  questions added after the initial 112, a *second*, fully independent
  PDF read by a separate authoring pass stood in for human review), but
  that flag is an honest signal for an actual person to spot-check before
  treating this dataset as fully certified — it is not something a second
  LLM/agent pass can fully discharge on its own.
- **Cost figures are $0 unless you set the `EVAL_*_COST_PER_1K` env vars**
  to your actual Azure OpenAI contract rate — this framework has no way to
  know your negotiated pricing, so it never guesses a number.
