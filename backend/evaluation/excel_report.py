"""
Step 7 (Excel variant): builds an .xlsx workbook from a scored run —
evaluation/runs/<run_id>/scored_results.json + summary.json + the original
raw_results.jsonl (for the full question text, retrieved sources, and
timing/token figures scored_results.json doesn't repeat).

Sheets:
  - Run Info       run_id, scored-at timestamp, dataset size, model config,
                   and the Step 5 security-scope note.
  - Raw Results    one row per question — every captured/scored field. This
                   IS the per-question ground truth the brief asked for
                   ("maintaining the expected and actual answers in the
                   excel sheet"): expected_answer / generated_answer side
                   by side, plus every metric.
  - Dashboard      formulas (AVERAGE/AVERAGEIFS/COUNTIF over the Raw
                   Results sheet — never hardcoded numbers) + charts, so
                   editing a raw result (e.g. a human overriding a judge
                   score after manual review) recalculates the dashboard.
  - Failures       one row per failed question, full Step 7(C) detail
                   (expected vs. actual, retrieved context, failure
                   category, possible reason, suggested improvement).
  - Run History    one row per run recorded in evaluation/runs/history.json
                   — Step 8 regression tracking across runs over time.

Formulas reference the Raw Results sheet by name (e.g.
'=AVERAGE(RawResults!L2:L453)') so the sheet name must never contain a
space — see openpyxl gotcha: a space in a sheet name breaks an unquoted
cross-sheet reference; 'RawResults' and 'RunHistory' are one word on
purpose.

Usage:
    python -m evaluation.excel_report --run-id run_20261218_full
"""

from __future__ import annotations

import argparse
import json

from openpyxl import Workbook
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from evaluation import storage

_FONT_NAME = "Arial"
_HEADER_FILL = PatternFill(start_color="1F2937", end_color="1F2937", fill_type="solid")
_HEADER_FONT = Font(name=_FONT_NAME, bold=True, color="FFFFFF")
_WRAP = Alignment(wrap_text=True, vertical="top")


def _style_header(ws, row: int = 1) -> None:
    for cell in ws[row]:
        cell.font = _HEADER_FONT
        cell.fill = _HEADER_FILL
        cell.alignment = Alignment(vertical="center")


def _autosize(ws, widths: dict[str, int]) -> None:
    for col, width in widths.items():
        ws.column_dimensions[col].width = width


def _finish_chart(chart, title: str) -> None:
    chart.title = title
    chart.roundedCorners = False
    if chart.legend is not None:
        chart.legend.overlay = False
    if chart.title is not None:
        chart.title.overlay = False
    if hasattr(chart, "x_axis"):
        chart.x_axis.delete = False
        chart.y_axis.delete = False


_AS_LIST = lambda v: v if isinstance(v, list) else ([] if v is None else [v])  # noqa: E731


def _raw_results_columns() -> list[str]:
    return [
        "question_id", "question_type", "question", "is_answerable",
        "needs_human_verification", "expected_document_id", "expected_page_number",
        "expected_answer", "generated_answer",
        "retrieved_document_ids", "retrieval_mode",
        "context_precision", "context_recall", "hit_at_k", "reciprocal_rank",
        "answer_correctness", "completeness", "hallucinated_claims_count",
        "citation_accuracy", "faithfulness", "answer_relevancy",
        "handled_well", "failure_category",
        "total_time_s", "retrieval_time_s", "llm_time_s",
        "prompt_tokens", "completion_tokens", "total_tokens", "estimated_cost_usd",
        "pipeline_error",
    ]


def _build_raw_rows(raw_by_id: dict, scored_by_id: dict, failure_by_id: dict) -> list[list]:
    rows = []
    for qid, raw in raw_by_id.items():
        scored = scored_by_id.get(qid, {})
        retrieval = scored.get("retrieval") or {}
        generation = scored.get("generation") or {}
        ragas = scored.get("ragas") or {}
        special = scored.get("special_case") or {}
        failure = failure_by_id.get(qid)
        citation = generation.get("citation") or {}

        rows.append(
            [
                qid,
                raw.get("question_type"),
                raw.get("question"),
                raw.get("is_answerable"),
                raw.get("needs_human_verification"),
                json.dumps(raw.get("expected_document_id")) if isinstance(raw.get("expected_document_id"), list) else raw.get("expected_document_id"),
                json.dumps(raw.get("expected_page_number")) if isinstance(raw.get("expected_page_number"), list) else raw.get("expected_page_number"),
                raw.get("expected_answer"),
                raw.get("generated_answer"),
                ", ".join(raw.get("retrieved_document_ids") or []),
                raw.get("retrieval_mode"),
                retrieval.get("context_precision"),
                retrieval.get("context_recall"),
                retrieval.get("hit_at_k"),
                retrieval.get("reciprocal_rank"),
                generation.get("answer_correctness"),
                generation.get("completeness"),
                len(generation.get("hallucinated_claims") or []),
                citation.get("accuracy"),
                ragas.get("faithfulness"),
                ragas.get("answer_relevancy"),
                special.get("handled_well"),
                failure.get("failure_category") if failure else None,
                raw.get("total_time_s"),
                raw.get("retrieval_time_s"),
                raw.get("llm_time_s"),
                raw.get("prompt_tokens"),
                raw.get("completion_tokens"),
                raw.get("total_tokens"),
                raw.get("estimated_cost_usd"),
                raw.get("error"),
            ]
        )
    return rows


def _write_run_info(wb: Workbook, summary: dict) -> None:
    ws = wb.active
    ws.title = "Run Info"
    rows = [
        ("Run ID", summary["run_id"]),
        ("Scored at", summary.get("scored_at")),
        ("Dataset question count", summary.get("dataset_question_count")),
        ("Chat deployment", (summary.get("config") or {}).get("chat_deployment")),
        ("Embedding deployment", (summary.get("config") or {}).get("embedding_deployment")),
        ("API version", (summary.get("config") or {}).get("api_version")),
        ("Reasoning effort", (summary.get("config") or {}).get("reasoning_effort")),
        ("", ""),
        ("Security / access-control evaluation (Step 5)", summary.get("security_rbac_evaluation", "")),
    ]
    for r, (label, value) in enumerate(rows, start=1):
        ws.cell(row=r, column=1, value=label).font = Font(name=_FONT_NAME, bold=True)
        cell = ws.cell(row=r, column=2, value=value)
        cell.font = Font(name=_FONT_NAME)
        cell.alignment = _WRAP
    ws.column_dimensions["A"].width = 32
    ws.column_dimensions["B"].width = 100


def _write_raw_results(wb: Workbook, raw_by_id: dict, scored_by_id: dict, failure_by_id: dict) -> int:
    ws = wb.create_sheet("RawResults")
    columns = _raw_results_columns()
    ws.append(columns)
    _style_header(ws)

    rows = _build_raw_rows(raw_by_id, scored_by_id, failure_by_id)
    for row in rows:
        ws.append(row)

    for row_cells in ws.iter_rows(min_row=2):
        for cell in row_cells:
            cell.font = Font(name=_FONT_NAME, size=10)
            if isinstance(cell.value, str) and len(cell.value) > 60:
                cell.alignment = _WRAP

    widths = {
        "A": 10, "B": 18, "C": 50, "D": 10, "E": 14, "F": 16, "G": 12,
        "H": 55, "I": 55, "J": 20, "K": 12,
        "L": 10, "M": 10, "N": 8, "O": 10,
        "P": 10, "Q": 10, "R": 10, "S": 10, "T": 10, "U": 10,
        "V": 10, "W": 16,
        "X": 10, "Y": 10, "Z": 10, "AA": 10, "AB": 10, "AC": 10, "AD": 10, "AE": 12,
    }
    _autosize(ws, widths)
    ws.freeze_panes = "A2"
    return len(rows)


def _col_letter(columns: list[str], name: str) -> str:
    return get_column_letter(columns.index(name) + 1)


def _write_dashboard(wb: Workbook, n_rows: int) -> None:
    ws = wb.create_sheet("Dashboard", 1)
    columns = _raw_results_columns()
    last = n_rows + 1  # +1 for header row

    def rng(col_name: str) -> str:
        c = _col_letter(columns, col_name)
        return f"RawResults!{c}2:{c}{last}"

    ws["A1"] = "RAG Evaluation Dashboard"
    ws["A1"].font = Font(name=_FONT_NAME, bold=True, size=16)
    ws["A2"] = "All figures below are FORMULAS over the RawResults sheet — edit a raw result there and these recalculate."
    ws["A2"].font = Font(name=_FONT_NAME, italic=True, size=10)

    ws["A4"] = "Overall scores (A)"
    ws["A4"].font = Font(name=_FONT_NAME, bold=True, size=12)
    # Kept deliberately short: only the numbers worth a glance. Hit Rate@K
    # and MRR are left off on purpose — close to meaningless in scoped
    # mode (no real ranking there, see evaluation/README.md "Known
    # limitations"); drill into RawResults directly if those are ever
    # needed. Faithfulness/Answer Relevancy are left off too since they're
    # blank whenever Ragas was skipped (AVERAGE of an all-blank range
    # errors out, not just reads as 0).
    metrics_table = [
        ("Answer Correctness (mean)", f"=AVERAGE({rng('answer_correctness')})"),
        ("Completeness (mean)", f"=AVERAGE({rng('completeness')})"),
        ("Context Recall (mean)", f"=AVERAGE({rng('context_recall')})"),
        ("Context Precision (mean)", f"=AVERAGE({rng('context_precision')})"),
        ("Citation Accuracy (mean)", f"=AVERAGE({rng('citation_accuracy')})"),
        ("Hallucination rate", f"=COUNTIF({rng('hallucinated_claims_count')},\">0\")/COUNTA({rng('question_type')})"),
        ("Unanswerable/ambiguous handled well", f"=COUNTIF({rng('handled_well')},TRUE)"),
        ("Total questions", f"=COUNTA({rng('question_type')})"),
        ("Total failures", f"=COUNTA({rng('failure_category')})"),
    ]
    start_row = 5
    for i, (label, formula) in enumerate(metrics_table):
        r = start_row + i
        ws.cell(row=r, column=1, value=label).font = Font(name=_FONT_NAME)
        cell = ws.cell(row=r, column=2, value=formula)
        cell.font = Font(name=_FONT_NAME, bold=True)
        cell.number_format = "0.000"
    metrics_end_row = start_row + len(metrics_table) - 1

    # Category breakdown table (B)
    cat_header_row = metrics_end_row + 3
    ws.cell(row=cat_header_row, column=1, value="Category-wise breakdown (B)").font = Font(name=_FONT_NAME, bold=True, size=12)
    header_row = cat_header_row + 1
    headers = ["Question Type", "n", "Context Recall", "Answer Correctness", "Completeness", "n Failures"]
    for c, h in enumerate(headers, start=1):
        ws.cell(row=header_row, column=c, value=h).font = Font(name=_FONT_NAME, bold=True)

    qtype_col = _col_letter(columns, "question_type")
    recall_col = _col_letter(columns, "context_recall")
    correctness_col = _col_letter(columns, "answer_correctness")
    completeness_col = _col_letter(columns, "completeness")
    failure_col = _col_letter(columns, "failure_category")

    categories = [
        "simple_factual", "detailed", "workflow", "multi_step", "document_specific",
        "multi_document", "unanswerable", "ambiguous",
    ]
    cat_data_start = header_row + 1
    for i, cat in enumerate(categories):
        r = cat_data_start + i
        qr = f"RawResults!{qtype_col}2:{qtype_col}{last}"
        ws.cell(row=r, column=1, value=cat).font = Font(name=_FONT_NAME)
        ws.cell(row=r, column=2, value=f'=COUNTIF({qr},A{r})')
        ws.cell(row=r, column=3, value=f'=IFERROR(AVERAGEIFS(RawResults!{recall_col}2:{recall_col}{last},{qr},A{r}),"")')
        ws.cell(row=r, column=4, value=f'=IFERROR(AVERAGEIFS(RawResults!{correctness_col}2:{correctness_col}{last},{qr},A{r}),"")')
        ws.cell(row=r, column=5, value=f'=IFERROR(AVERAGEIFS(RawResults!{completeness_col}2:{completeness_col}{last},{qr},A{r}),"")')
        ws.cell(row=r, column=6, value=f'=COUNTIFS({qr},A{r},RawResults!{failure_col}2:{failure_col}{last},"<>")')
        for col in (3, 4, 5):
            ws.cell(row=r, column=col).number_format = "0.000"
    cat_data_end = cat_data_start + len(categories) - 1

    # Failure category counts (for the pie chart)
    fail_header_row = cat_data_end + 3
    ws.cell(row=fail_header_row, column=1, value="Failures by category").font = Font(name=_FONT_NAME, bold=True, size=12)
    fail_categories = [
        "document_extraction_or_chunking", "retrieval", "missing_context",
        "prompt", "llm_generation", "citation_issue", "pipeline_error",
    ]
    fail_row_start = fail_header_row + 1
    for i, cat in enumerate(fail_categories):
        r = fail_row_start + i
        ws.cell(row=r, column=1, value=cat).font = Font(name=_FONT_NAME)
        ws.cell(row=r, column=2, value=f'=COUNTIF(RawResults!{failure_col}2:{failure_col}{last},A{r})')
    fail_row_end = fail_row_start + len(fail_categories) - 1

    # Performance table
    perf_header_row = fail_row_end + 3
    ws.cell(row=perf_header_row, column=1, value="Performance (Step 6)").font = Font(name=_FONT_NAME, bold=True, size=12)
    # Retrieval/LLM latency split and tokens-per-query are left off the
    # dashboard on purpose — secondary detail, not a glance-level number;
    # still in RawResults for drill-down.
    perf_rows = [
        ("Response time, mean (s)", f"=AVERAGE({rng('total_time_s')})"),
        ("Response time, P95 (s)", f"=PERCENTILE({rng('total_time_s')},0.95)"),
        ("Total cost (USD)", f"=SUM({rng('estimated_cost_usd')})"),
    ]
    for i, (label, formula) in enumerate(perf_rows):
        r = perf_header_row + 1 + i
        ws.cell(row=r, column=1, value=label).font = Font(name=_FONT_NAME)
        cell = ws.cell(row=r, column=2, value=formula)
        cell.font = Font(name=_FONT_NAME, bold=True)
        cell.number_format = "0.000"
    perf_row_end = perf_header_row + len(perf_rows)

    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 18
    for col in "CDEF":
        ws.column_dimensions[col].width = 16

    # --- Charts ---
    metrics_chart = BarChart()
    metrics_chart.type = "bar"
    data = Reference(ws, min_col=2, min_row=start_row, max_row=metrics_end_row)
    cats = Reference(ws, min_col=1, min_row=start_row, max_row=metrics_end_row)
    metrics_chart.add_data(data, titles_from_data=False)
    metrics_chart.set_categories(cats)
    metrics_chart.series[0].tx = None
    _finish_chart(metrics_chart, "Per-metric scores")
    ws.add_chart(metrics_chart, f"D{start_row}")

    category_chart = BarChart()
    category_chart.type = "col"
    cat_data = Reference(ws, min_col=3, max_col=4, min_row=header_row, max_row=cat_data_end)
    cat_cats = Reference(ws, min_col=1, min_row=cat_data_start, max_row=cat_data_end)
    category_chart.add_data(cat_data, titles_from_data=True)
    category_chart.set_categories(cat_cats)
    _finish_chart(category_chart, "Category performance: Retrieval vs. Generation")
    ws.add_chart(category_chart, f"D{cat_header_row}")

    fail_chart = PieChart()
    fail_data = Reference(ws, min_col=2, min_row=fail_row_start, max_row=fail_row_end)
    fail_cats = Reference(ws, min_col=1, min_row=fail_row_start, max_row=fail_row_end)
    fail_chart.add_data(fail_data, titles_from_data=False)
    fail_chart.set_categories(fail_cats)
    _finish_chart(fail_chart, "Failed questions by category")
    ws.add_chart(fail_chart, f"D{fail_header_row}")

    perf_chart = BarChart()
    perf_chart.type = "col"
    perf_data = Reference(ws, min_col=2, min_row=perf_header_row + 1, max_row=perf_row_end)
    perf_cats = Reference(ws, min_col=1, min_row=perf_header_row + 1, max_row=perf_row_end)
    perf_chart.add_data(perf_data, titles_from_data=False)
    perf_chart.set_categories(perf_cats)
    _finish_chart(perf_chart, "Response time / tokens / cost")
    ws.add_chart(perf_chart, f"D{perf_header_row}")


def _write_failures(wb: Workbook, failure_rows: list[dict]) -> None:
    ws = wb.create_sheet("Failures")
    columns = [
        "question_id", "question_type", "failure_category", "question",
        "expected_source", "expected_answer", "generated_answer",
        "retrieved_context_summary", "possible_reason", "suggested_improvement",
    ]
    ws.append(columns)
    _style_header(ws)
    for f in failure_rows:
        ws.append(
            [
                f["question_id"], f["question_type"], f["failure_category"], f["question"],
                f.get("expected_source"), f.get("expected_answer"), f.get("generated_answer"),
                ", ".join(f.get("retrieved_context_summary") or []),
                f.get("possible_reason"), f.get("suggested_improvement"),
            ]
        )
    for row_cells in ws.iter_rows(min_row=2):
        for cell in row_cells:
            cell.font = Font(name=_FONT_NAME, size=10)
            cell.alignment = _WRAP
    widths = {"A": 10, "B": 16, "C": 26, "D": 45, "E": 18, "F": 45, "G": 45, "H": 40, "I": 45, "J": 45}
    _autosize(ws, widths)
    ws.freeze_panes = "A2"


def _write_run_history(wb: Workbook) -> None:
    ws = wb.create_sheet("RunHistory")
    history = storage.list_runs()
    columns = [
        "run_id", "scored_at", "chat_deployment", "embedding_deployment",
        "context_recall_mean", "answer_correctness_mean", "completeness_mean",
        "hallucination_rate", "faithfulness_mean", "n_failures", "response_time_p95_s",
    ]
    ws.append(columns)
    _style_header(ws)
    for h in history:
        cfg = h.get("config") or {}
        headline = h.get("headline") or {}
        ws.append(
            [
                h.get("run_id"), h.get("scored_at"), cfg.get("chat_deployment"), cfg.get("embedding_deployment"),
                headline.get("context_recall_mean"), headline.get("answer_correctness_mean"),
                headline.get("completeness_mean"), headline.get("hallucination_rate"),
                headline.get("faithfulness_mean"), headline.get("n_failures"), headline.get("response_time_p95_s"),
            ]
        )
    for row_cells in ws.iter_rows(min_row=2):
        for cell in row_cells:
            cell.font = Font(name=_FONT_NAME, size=10)
    widths = {"A": 24, "B": 26, "C": 18, "D": 20, "E": 16, "F": 18, "G": 16, "H": 16, "I": 16, "J": 12, "K": 16}
    _autosize(ws, widths)

    if len(history) >= 2:
        chart = BarChart()
        chart.type = "col"
        last = len(history) + 1
        data = Reference(ws, min_col=5, max_col=6, min_row=1, max_row=last)
        cats = Reference(ws, min_col=1, min_row=2, max_row=last)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        _finish_chart(chart, "Run-over-run comparison (D): Context Recall vs. Answer Correctness")
        ws.add_chart(chart, f"A{last + 3}")


def build_workbook(run_id: str) -> str:
    raw_records = storage.load_raw_results(run_id)
    raw_by_id = {r["question_id"]: r for r in raw_records}

    scored_records = json.loads((storage.run_dir(run_id) / "scored_results.json").read_text(encoding="utf-8"))
    scored_by_id = {r["question_id"]: r for r in scored_records}

    summary = storage.load_summary(run_id)
    failure_rows = summary.get("failure_rows", [])
    failure_by_id = {f["question_id"]: f for f in failure_rows}

    wb = Workbook()
    _write_run_info(wb, summary)
    n_rows = _write_raw_results(wb, raw_by_id, scored_by_id, failure_by_id)
    _write_dashboard(wb, n_rows)
    _write_failures(wb, failure_rows)
    _write_run_history(wb)

    out_path = storage.run_dir(run_id) / "evaluation_report.xlsx"
    wb.save(out_path)
    return str(out_path)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args(argv)
    path = build_workbook(args.run_id)
    print(f"Workbook: {path}")


if __name__ == "__main__":
    main()
