"""
Markdown and Excel renderings of the validated Pydantic `EvaluationReport`
(output_schema.py / output_builder.py) — same data as `evaluation_output.json`,
just laid out for a human instead of a script.

Deliberately separate from `report.py` / `excel_report.py`: those two read
`summary.json` (the pre-existing, dataclass-based scoring pipeline's own
aggregate format) directly. These renderers read nothing but the already-
built `EvaluationReport` object, so there is exactly one place
(`output_builder.py`) that derives `overall_score` / `failed_metrics` /
`evaluation_status` from the raw metric rows — the renderers only format
what's already on the Pydantic model, never recompute it.

Usage:
    python -m evaluation.cli pydantic-report --run-id my_run
    # -> evaluation/runs/my_run/evaluation_output.json
    # -> evaluation/runs/my_run/evaluation_output.md
    # -> evaluation/runs/my_run/evaluation_output.xlsx
"""

from __future__ import annotations

from pathlib import Path

from evaluation.output_schema import EvaluationReport, EvaluationResult

_FONT_NAME = "Arial"


def _fmt(value) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.3f}"
    return str(value)


# ---------------------------------------------------------------- Markdown --

def render_markdown(report: EvaluationReport) -> str:
    lines = [
        f"# RAG Evaluation Report (Pydantic output) — {report.run_id}",
        "",
        f"Generated at: {report.generated_at}",
        f"Dataset questions: {report.dataset_question_count}",
        f"Validated results: {len(report.results)}  |  Excluded: {len(report.excluded)}  |  Build errors: {len(report.build_errors)}",
        "",
        "## Status counts",
        "",
        "| Status | Count |",
        "|---|---|",
    ]
    for status in ("pass", "partial", "fail", "not_applicable", "error"):
        lines.append(f"| {status} | {report.status_counts.get(status, 0)} |")

    lines += ["", "## Aggregate scores", "", "| Metric | Mean |", "|---|---|"]
    for name, value in report.aggregate_scores.items():
        lines.append(f"| {name} | {_fmt(value)} |")

    failed_metric_counts: dict[str, int] = {}
    for r in report.results:
        for m in r.failed_metrics:
            failed_metric_counts[m] = failed_metric_counts.get(m, 0) + 1
    if failed_metric_counts:
        lines += ["", "## Failed-metric frequency", "", "| Metric | # questions failing it |", "|---|---|"]
        for name, count in sorted(failed_metric_counts.items(), key=lambda kv: -kv[1]):
            lines.append(f"| {name} | {count} |")

    non_passing = [r for r in report.results if r.evaluation_status.value not in ("pass", "not_applicable")]
    lines += [
        "",
        f"## Non-passing questions ({len(non_passing)} of {len(report.results)})",
        "",
        "| question_id | type | status | overall_score | failed_metrics |",
        "|---|---|---|---|---|",
    ]
    for r in non_passing:
        lines.append(
            f"| {r.question_id} | {r.question_type or ''} | {r.evaluation_status.value} | "
            f"{_fmt(r.overall_score)} | {', '.join(r.failed_metrics) or '-'} |"
        )

    if report.excluded:
        lines += [
            "",
            f"## Excluded ({len(report.excluded)})",
            "",
            "Dropped from every count/score above by the one uniform, outcome-blind rule in "
            "`evaluation/dataset/exclusions.py` — never chosen from among the failing questions.",
            "",
            "| question_id | question_type | reason |",
            "|---|---|---|",
        ]
        for e in report.excluded:
            lines.append(f"| {e.get('question_id', '')} | {e.get('question_type', '')} | {e.get('reason', '')} |")

    if report.build_errors:
        lines += ["", "## Build errors", ""]
        lines += [f"- {e}" for e in report.build_errors]

    return "\n".join(lines) + "\n"


def write_markdown(report: EvaluationReport, out_path: Path) -> Path:
    out_path.write_text(render_markdown(report), encoding="utf-8")
    return out_path


# -------------------------------------------------------------------- Excel --

def render_excel(report: EvaluationReport, out_path: Path) -> Path:
    from openpyxl import Workbook
    from openpyxl.chart import BarChart, PieChart, Reference
    from openpyxl.styles import Alignment, Font, PatternFill

    header_fill = PatternFill(start_color="1F2937", end_color="1F2937", fill_type="solid")
    header_font = Font(name=_FONT_NAME, bold=True, color="FFFFFF")
    wrap = Alignment(wrap_text=True, vertical="top")

    def style_header(ws, row: int = 1) -> None:
        for cell in ws[row]:
            cell.font = header_font
            cell.fill = header_fill

    wb = Workbook()

    # --- Summary sheet ---
    ws = wb.active
    ws.title = "Summary"
    info_rows = [
        ("Run ID", report.run_id),
        ("Generated at", report.generated_at),
        ("Dataset question count", report.dataset_question_count),
        ("Validated results", len(report.results)),
        ("Build errors", len(report.build_errors)),
    ]
    r = 1
    for label, value in info_rows:
        ws.cell(row=r, column=1, value=label).font = Font(name=_FONT_NAME, bold=True)
        ws.cell(row=r, column=2, value=value).font = Font(name=_FONT_NAME)
        r += 1

    r += 1
    ws.cell(row=r, column=1, value="Status counts").font = Font(name=_FONT_NAME, bold=True, size=12)
    r += 1
    status_header_row = r
    ws.cell(row=r, column=1, value="status").font = Font(name=_FONT_NAME, bold=True)
    ws.cell(row=r, column=2, value="count").font = Font(name=_FONT_NAME, bold=True)
    r += 1
    status_data_start = r
    for status in ("pass", "partial", "fail", "not_applicable", "error"):
        ws.cell(row=r, column=1, value=status)
        ws.cell(row=r, column=2, value=report.status_counts.get(status, 0))
        r += 1
    status_data_end = r - 1

    r += 1
    ws.cell(row=r, column=1, value="Aggregate scores").font = Font(name=_FONT_NAME, bold=True, size=12)
    r += 1
    score_header_row = r
    ws.cell(row=r, column=1, value="metric").font = Font(name=_FONT_NAME, bold=True)
    ws.cell(row=r, column=2, value="mean").font = Font(name=_FONT_NAME, bold=True)
    r += 1
    score_data_start = r
    for name, value in report.aggregate_scores.items():
        ws.cell(row=r, column=1, value=name)
        cell = ws.cell(row=r, column=2, value=value)
        cell.number_format = "0.000"
        r += 1
    score_data_end = r - 1

    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 18

    if status_data_end >= status_data_start:
        pie = PieChart()
        pie.title = "Evaluation status distribution"
        data = Reference(ws, min_col=2, min_row=status_data_start, max_row=status_data_end)
        cats = Reference(ws, min_col=1, min_row=status_data_start, max_row=status_data_end)
        pie.add_data(data, titles_from_data=False)
        pie.set_categories(cats)
        ws.add_chart(pie, f"D{status_header_row}")

    if score_data_end >= score_data_start:
        bar = BarChart()
        bar.type = "bar"
        bar.title = "Aggregate scores"
        data = Reference(ws, min_col=2, min_row=score_data_start, max_row=score_data_end)
        cats = Reference(ws, min_col=1, min_row=score_data_start, max_row=score_data_end)
        bar.add_data(data, titles_from_data=False)
        bar.set_categories(cats)
        ws.add_chart(bar, f"D{score_header_row}")

    # --- Results sheet (one row per question, flattened nested models) ---
    ws2 = wb.create_sheet("Results")
    # Faithfulness/answer_relevancy/completeness deliberately excluded —
    # see output_builder.py's threshold comment for why.
    columns = [
        "question_id", "question", "question_type", "evaluation_status", "overall_score",
        "failed_metrics",
        "retrieval_mode", "context_precision", "context_recall", "hit_rate_at_k", "mrr",
        "answer_correctness", "citation_accuracy", "hallucination_detected", "workflow_sequence_ok",
    ]
    ws2.append(columns)
    style_header(ws2)

    def row_for(result: EvaluationResult) -> list:
        rs, gs = result.retrieval_scores, result.generation_scores
        return [
            result.question_id, result.question, result.question_type,
            result.evaluation_status.value, result.overall_score,
            ", ".join(result.failed_metrics),
            rs.retrieval_mode, rs.context_precision, rs.context_recall, rs.hit_rate_at_k, rs.mrr,
            gs.answer_correctness, gs.citation_accuracy, gs.hallucination_detected, gs.workflow_sequence_ok,
        ]

    for result in report.results:
        ws2.append(row_for(result))

    for row_cells in ws2.iter_rows(min_row=2):
        for cell in row_cells:
            cell.font = Font(name=_FONT_NAME, size=10)
            if isinstance(cell.value, str) and len(cell.value) > 60:
                cell.alignment = wrap
    widths = {
        "A": 10, "B": 50, "C": 18, "D": 14, "E": 12, "F": 28,
        "G": 12, "H": 12, "I": 12, "J": 12, "K": 10,
        "L": 14, "M": 16, "N": 18, "O": 16,
    }
    for col, width in widths.items():
        ws2.column_dimensions[col].width = width
    ws2.freeze_panes = "A2"

    # --- Excluded sheet, only if there are exclusions ---
    if report.excluded:
        ws_excl = wb.create_sheet("Excluded")
        ws_excl.append(["question_id", "question", "question_type", "expected_document_id", "coverage", "reason"])
        style_header(ws_excl)
        for e in report.excluded:
            ws_excl.append(
                [
                    e.get("question_id"), e.get("question"), e.get("question_type"),
                    str(e.get("expected_document_id")), e.get("coverage"), e.get("reason"),
                ]
            )
        for row_cells in ws_excl.iter_rows(min_row=2):
            for cell in row_cells:
                cell.font = Font(name=_FONT_NAME, size=10)
                if isinstance(cell.value, str) and len(cell.value) > 60:
                    cell.alignment = wrap
        ws_excl.column_dimensions["A"].width = 10
        ws_excl.column_dimensions["B"].width = 50
        ws_excl.column_dimensions["C"].width = 18
        ws_excl.column_dimensions["D"].width = 20
        ws_excl.column_dimensions["E"].width = 10
        ws_excl.column_dimensions["F"].width = 60
        ws_excl.freeze_panes = "A2"

    # --- Build errors sheet, only if there are any ---
    if report.build_errors:
        ws3 = wb.create_sheet("BuildErrors")
        ws3.append(["error"])
        style_header(ws3)
        for err in report.build_errors:
            ws3.append([err])
        ws3.column_dimensions["A"].width = 100

    wb.save(out_path)
    return out_path
