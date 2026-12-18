"""
Step 7: consolidated evaluation report —
  (A) overall scores
  (B) category-wise breakdown
  (C) failed-question analysis (from evaluation/failures.py)
  (D) a dashboard: overall performance, per-metric scores, category
      performance, failed questions, retrieval-vs-generation performance,
      response time/tokens, and historical run comparison.

Produces two local files under evaluation/runs/<run_id>/ — nothing is
published anywhere; this may contain the client's internal SOP content
and generated answers, so it stays on disk unless a person explicitly
chooses to share it:
  - report.md       human-readable summary (A/B/C + the security-scope note)
  - dashboard.html  a single self-contained HTML file (Chart.js via CDN)
                     with the run's summary.json and evaluation/runs/
                     history.json embedded inline — open it directly in a
                     browser, no server needed.

Usage:
    python -m evaluation.report --run-id run_20261218_full
"""

from __future__ import annotations

import argparse
import json

from evaluation import storage


def _fmt(value) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.3f}"
    return str(value)


def _markdown_report(summary: dict) -> str:
    run_id = summary["run_id"]
    headline = summary["headline"]
    lines = [
        f"# RAG Evaluation Report — {run_id}",
        "",
        f"Scored at: {summary.get('scored_at')}",
        f"Dataset questions: {summary.get('dataset_question_count')}",
        f"Config: `{json.dumps(summary.get('config', {}))}`",
        "",
        "## (A) Overall scores",
        "",
        "| Metric | Value |",
        "|---|---|",
    ]
    for key in (
        "context_precision_mean", "context_recall_mean", "hit_rate_at_k_mean", "mrr_mean",
        "answer_correctness_mean", "completeness_mean", "hallucination_rate",
        "citation_accuracy_mean", "faithfulness_mean", "answer_relevancy_mean",
        "unanswerable_handled_well_rate", "ambiguous_handled_well_rate",
        "n_failures", "api_error_rate", "response_time_p95_s",
    ):
        lines.append(f"| {key} | {_fmt(headline.get(key))} |")

    lines += [
        "",
        "> Faithfulness (grounding in retrieved context) and Answer Correctness "
        "(matches verified ground truth) are reported SEPARATELY and must stay "
        "that way — a faithful answer can still be a wrong one if the retrieved "
        "context itself was wrong for the question. Likewise a high retrieval "
        "score is never, by itself, read as proof the generated answer is "
        "correct.",
        "",
        "## Security / access-control evaluation (Step 5)",
        "",
        summary.get("security_rbac_evaluation", "Not recorded."),
        "",
        "## (B) Category-wise breakdown",
        "",
        "| Category | n | Context Recall | Answer Correctness | Completeness | Failures |",
        "|---|---|---|---|---|---|",
    ]
    for cat, data in sorted(summary.get("category_breakdown", {}).items()):
        r = data.get("retrieval", {})
        g = data.get("generation", {})
        lines.append(
            f"| {cat} | {data['n']} | {_fmt(r.get('context_recall_mean'))} | "
            f"{_fmt(g.get('answer_correctness_mean'))} | {_fmt(g.get('completeness_mean'))} | "
            f"{data.get('n_failures', 0)} |"
        )

    special = summary.get("special_cases", {})
    if special:
        lines += ["", "### Unanswerable / ambiguous handling", ""]
        for cat, data in special.items():
            lines.append(f"- **{cat}**: {data['handled_well']}/{data['n']} handled well ({_fmt(data['handled_well_rate'])})")

    perf = summary.get("performance", {})
    lines += [
        "",
        "## (Step 6) Performance",
        "",
        f"- Response time: mean {_fmt(perf.get('response_time_s', {}).get('mean'))}s, "
        f"p95 {_fmt(perf.get('response_time_s', {}).get('p95'))}s",
        f"- Retrieval latency: mean {_fmt(perf.get('retrieval_latency_s', {}).get('mean'))}s",
        f"- LLM generation latency: mean {_fmt(perf.get('llm_generation_latency_s', {}).get('mean'))}s",
        f"- Tokens per query: mean {_fmt(perf.get('tokens', {}).get('total_mean'))}",
        f"- Estimated cost per query: ${_fmt(perf.get('cost_usd', {}).get('mean_per_query'))} "
        f"({perf.get('cost_usd', {}).get('note', '')})",
        f"- API error rate: {_fmt(perf.get('api_error_rate'))} ({perf.get('n_errors', 0)} error(s) of {perf.get('n_questions', 0)})",
        "",
        "## (C) Failed-question analysis",
        "",
        f"{summary['failures']['n_failures']} question(s) failed. By category: "
        f"{json.dumps(summary['failures']['by_category'])}",
        "",
    ]
    for f in summary.get("failure_rows", []):
        lines += [
            f"### {f['question_id']} — {f['failure_category']}",
            "",
            f"**Question:** {f['question']}",
            "",
            f"**Expected source:** {f.get('expected_source') or 'n/a'}",
            "",
            f"**Expected answer:** {f.get('expected_answer') or 'n/a'}",
            "",
            f"**Generated answer:** {f.get('generated_answer') or 'n/a'}",
            "",
            f"**Retrieved context:** {', '.join(f.get('retrieved_context_summary', [])) or 'n/a'}",
            "",
            f"**Possible reason:** {f['possible_reason']}",
            "",
            f"**Suggested improvement:** {f['suggested_improvement']}",
            "",
            "---",
            "",
        ]
    return "\n".join(lines)


_DASHBOARD_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>RAG Evaluation Dashboard — __RUN_ID__</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4"></script>
<style>
  body { font-family: -apple-system, Segoe UI, Roboto, sans-serif; margin: 0; padding: 24px; background: #f7f7f9; color: #1a1a1a; }
  h1 { font-size: 20px; margin-bottom: 4px; }
  .sub { color: #666; font-size: 13px; margin-bottom: 24px; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 16px; }
  .card { background: white; border-radius: 10px; padding: 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }
  .card h2 { font-size: 14px; margin: 0 0 12px; color: #333; }
  .stat-row { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 16px; }
  .stat { background: white; border-radius: 10px; padding: 14px 18px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); min-width: 130px; }
  .stat .v { font-size: 22px; font-weight: 600; }
  .stat .l { font-size: 11px; color: #777; text-transform: uppercase; letter-spacing: 0.03em; }
  table { width: 100%; border-collapse: collapse; font-size: 12px; }
  th, td { text-align: left; padding: 6px 8px; border-bottom: 1px solid #eee; vertical-align: top; }
  th { color: #777; font-weight: 600; }
  .cat-error { color: #b42318; font-weight: 600; }
  .note { font-size: 12px; color: #666; background: #fff8e6; border: 1px solid #f2d98f; border-radius: 8px; padding: 10px 14px; margin-bottom: 16px; }
  canvas { max-height: 280px; }
</style>
</head>
<body>
<h1>RAG Evaluation Dashboard</h1>
<div class="sub">Run: __RUN_ID__ &middot; Scored: __SCORED_AT__ &middot; __DATASET_COUNT__ questions &middot; config: __CONFIG__</div>

<div class="note">__SECURITY_NOTE__</div>

<div class="stat-row" id="stat-row"></div>

<div class="grid">
  <div class="card"><h2>Per-metric scores (A)</h2><canvas id="metricsChart"></canvas></div>
  <div class="card"><h2>Category performance (B)</h2><canvas id="categoryChart"></canvas></div>
  <div class="card"><h2>Retrieval vs. Generation (by category)</h2><canvas id="retrievalGenChart"></canvas></div>
  <div class="card"><h2>Response time &amp; tokens</h2><canvas id="perfChart"></canvas></div>
  <div class="card"><h2>Historical run comparison</h2><canvas id="historyChart"></canvas></div>
  <div class="card">
    <h2>Failed questions (C) — __N_FAILURES__</h2>
    <div style="max-height:280px; overflow:auto;">
      <table id="failuresTable">
        <thead><tr><th>ID</th><th>Type</th><th>Category</th><th>Possible reason</th></tr></thead>
        <tbody></tbody>
      </table>
    </div>
  </div>
</div>

<script>
const SUMMARY = __SUMMARY_JSON__;
const HISTORY = __HISTORY_JSON__;

function statCard(label, value) {
  const div = document.createElement('div');
  div.className = 'stat';
  const v = (value === null || value === undefined) ? 'n/a' : (typeof value === 'number' ? value.toFixed(3) : value);
  div.innerHTML = `<div class="v">${v}</div><div class="l">${label}</div>`;
  return div;
}

const statRow = document.getElementById('stat-row');
['context_recall_mean','answer_correctness_mean','completeness_mean','hallucination_rate',
 'faithfulness_mean','n_failures','api_error_rate','response_time_p95_s'].forEach(k => {
  statRow.appendChild(statCard(k, SUMMARY.headline[k]));
});

new Chart(document.getElementById('metricsChart'), {
  type: 'bar',
  data: {
    labels: Object.keys(SUMMARY.headline).filter(k => typeof SUMMARY.headline[k] === 'number'),
    datasets: [{
      label: 'score',
      data: Object.values(SUMMARY.headline).filter(v => typeof v === 'number'),
      backgroundColor: '#6366f1',
    }]
  },
  options: { indexAxis: 'y', plugins: { legend: { display: false } } }
});

const categories = Object.keys(SUMMARY.category_breakdown || {});
new Chart(document.getElementById('categoryChart'), {
  type: 'bar',
  data: {
    labels: categories,
    datasets: [
      { label: 'Context Recall', data: categories.map(c => (SUMMARY.category_breakdown[c].retrieval || {}).context_recall_mean ?? null), backgroundColor: '#60a5fa' },
      { label: 'Answer Correctness', data: categories.map(c => (SUMMARY.category_breakdown[c].generation || {}).answer_correctness_mean ?? null), backgroundColor: '#34d399' },
    ]
  },
  options: { scales: { y: { min: 0, max: 1 } } }
});

new Chart(document.getElementById('retrievalGenChart'), {
  type: 'radar',
  data: {
    labels: categories,
    datasets: [
      { label: 'Retrieval (context recall)', data: categories.map(c => (SUMMARY.category_breakdown[c].retrieval || {}).context_recall_mean ?? 0), borderColor: '#60a5fa', backgroundColor: 'rgba(96,165,250,0.2)' },
      { label: 'Generation (correctness)', data: categories.map(c => (SUMMARY.category_breakdown[c].generation || {}).answer_correctness_mean ?? 0), borderColor: '#34d399', backgroundColor: 'rgba(52,211,153,0.2)' },
    ]
  }
});

const perf = SUMMARY.performance || {};
new Chart(document.getElementById('perfChart'), {
  type: 'bar',
  data: {
    labels: ['response_time_mean_s', 'retrieval_latency_mean_s', 'llm_latency_mean_s', 'tokens_mean_(x1000)'],
    datasets: [{
      label: 'value',
      data: [
        (perf.response_time_s || {}).mean ?? 0,
        (perf.retrieval_latency_s || {}).mean ?? 0,
        (perf.llm_generation_latency_s || {}).mean ?? 0,
        ((perf.tokens || {}).total_mean ?? 0) / 1000,
      ],
      backgroundColor: ['#f59e0b', '#fb923c', '#f87171', '#a78bfa'],
    }]
  }
});

new Chart(document.getElementById('historyChart'), {
  type: 'line',
  data: {
    labels: HISTORY.map(h => h.run_id),
    datasets: [
      { label: 'Answer Correctness', data: HISTORY.map(h => (h.headline || {}).answer_correctness_mean ?? null), borderColor: '#34d399' },
      { label: 'Context Recall', data: HISTORY.map(h => (h.headline || {}).context_recall_mean ?? null), borderColor: '#60a5fa' },
      { label: 'Hallucination Rate', data: HISTORY.map(h => (h.headline || {}).hallucination_rate ?? null), borderColor: '#f87171' },
    ]
  },
  options: { scales: { y: { min: 0, max: 1 } } }
});

const tbody = document.querySelector('#failuresTable tbody');
(SUMMARY.failure_rows || []).forEach(f => {
  const tr = document.createElement('tr');
  tr.innerHTML = `<td>${f.question_id}</td><td>${f.question_type}</td><td class="cat-error">${f.failure_category}</td><td>${(f.possible_reason||'').slice(0,160)}</td>`;
  tbody.appendChild(tr);
});
</script>
</body>
</html>
"""


def _dashboard_html(summary: dict, history: list[dict]) -> str:
    html = _DASHBOARD_TEMPLATE
    html = html.replace("__RUN_ID__", summary["run_id"])
    html = html.replace("__SCORED_AT__", str(summary.get("scored_at")))
    html = html.replace("__DATASET_COUNT__", str(summary.get("dataset_question_count")))
    html = html.replace("__CONFIG__", json.dumps(summary.get("config", {})))
    html = html.replace("__SECURITY_NOTE__", summary.get("security_rbac_evaluation", ""))
    html = html.replace("__N_FAILURES__", str(summary["failures"]["n_failures"]))
    html = html.replace("__SUMMARY_JSON__", json.dumps(summary, ensure_ascii=False))
    html = html.replace("__HISTORY_JSON__", json.dumps(history, ensure_ascii=False))
    return html


def build_report(run_id: str) -> tuple[str, str]:
    summary = storage.load_summary(run_id)
    history = storage.list_runs()

    report_md = _markdown_report(summary)
    dashboard_html = _dashboard_html(summary, history)

    report_path = storage.run_dir(run_id) / "report.md"
    dashboard_path = storage.run_dir(run_id) / "dashboard.html"
    report_path.write_text(report_md, encoding="utf-8")
    dashboard_path.write_text(dashboard_html, encoding="utf-8")
    return str(report_path), str(dashboard_path)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args(argv)
    report_path, dashboard_path = build_report(args.run_id)
    print(f"Report:    {report_path}")
    print(f"Dashboard: {dashboard_path}")


if __name__ == "__main__":
    main()
