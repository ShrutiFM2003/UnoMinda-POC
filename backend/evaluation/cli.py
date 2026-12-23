"""
Single entrypoint for the whole evaluation framework. Each subcommand just
delegates to the module that actually does the work (capture/run_rag.py,
runner.py, report.py, compare.py, dataset/build_dataset.py) — this file
adds no behavior of its own, only a friendlier CLI surface over them.

Usage:
    python -m evaluation.cli validate-dataset
    python -m evaluation.cli run [--run-id ID] [--limit N] [--resume]
    python -m evaluation.cli score --run-id ID [--skip-ragas] [--skip-judge]
    python -m evaluation.cli report --run-id ID
    python -m evaluation.cli pydantic-report --run-id ID
    python -m evaluation.cli compare --baseline A --candidate B
    python -m evaluation.cli list-runs

    # typical end-to-end, on a fresh run_id:
    python -m evaluation.cli run --run-id run_2026_12_18
    python -m evaluation.cli score --run-id run_2026_12_18
    python -m evaluation.cli report --run-id run_2026_12_18
"""

from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    parser = argparse.ArgumentParser(prog="python -m evaluation.cli", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("validate-dataset", help="Validate questions.json against the schema.")
    sub.add_parser(
        "exclude-invalid",
        help="Write evaluation/dataset/excluded_questions.json: the outcome-blind exclusion rule "
        "in evaluation/dataset/exclusions.py.",
    )

    p_run = sub.add_parser("run", help="Step 2: execute the dataset against the real RAG pipeline.")
    p_run.add_argument("--run-id", default=None)
    p_run.add_argument("--resume", action="store_true")
    p_run.add_argument("--limit", type=int, default=None)
    p_run.add_argument("--question-ids", default=None)
    p_run.add_argument("--dataset-path", default=None, help="Use an alternate dataset JSON file.")
    p_run.add_argument("--concurrency", type=int, default=1, help="Run N questions concurrently.")

    p_score = sub.add_parser("score", help="Steps 3/4/6/7(C): score a captured run.")
    p_score.add_argument("--run-id", required=True)
    p_score.add_argument("--skip-ragas", action="store_true")
    p_score.add_argument("--skip-judge", action="store_true")

    p_report = sub.add_parser("report", help="Step 7: build report.md + dashboard.html for a scored run.")
    p_report.add_argument("--run-id", required=True)

    p_pyd = sub.add_parser(
        "pydantic-report",
        help="Build the validated Pydantic EvaluationReport (output_schema.py) for a scored run.",
    )
    p_pyd.add_argument("--run-id", required=True)
    p_pyd.add_argument("--skip-md", action="store_true")
    p_pyd.add_argument("--skip-xlsx", action="store_true")
    p_pyd.add_argument("--write-json", action="store_true", help="Also write evaluation_output.json.")

    p_compare = sub.add_parser("compare", help="Step 8: diff two scored runs.")
    p_compare.add_argument("--baseline", required=True)
    p_compare.add_argument("--candidate", required=True)

    sub.add_parser("list-runs", help="List every scored run and its headline metrics.")

    args = parser.parse_args(argv)

    if args.command == "validate-dataset":
        from evaluation.dataset.build_dataset import main as m
        m([])
    elif args.command == "exclude-invalid":
        from evaluation.dataset.exclusions import main as m
        m([])
    elif args.command == "run":
        from evaluation.capture.run_rag import main as m
        run_argv = []
        if args.run_id:
            run_argv += ["--run-id", args.run_id]
        if args.resume:
            run_argv += ["--resume"]
        if args.limit:
            run_argv += ["--limit", str(args.limit)]
        if args.question_ids:
            run_argv += ["--question-ids", args.question_ids]
        if args.dataset_path:
            run_argv += ["--dataset-path", args.dataset_path]
        if args.concurrency:
            run_argv += ["--concurrency", str(args.concurrency)]
        m(run_argv)
    elif args.command == "score":
        from evaluation.runner import main as m
        score_argv = ["--run-id", args.run_id]
        if args.skip_ragas:
            score_argv.append("--skip-ragas")
        if args.skip_judge:
            score_argv.append("--skip-judge")
        m(score_argv)
    elif args.command == "report":
        from evaluation.report import main as m
        m(["--run-id", args.run_id])
    elif args.command == "pydantic-report":
        from evaluation.output_builder import main as m
        pyd_argv = ["--run-id", args.run_id]
        if args.skip_md:
            pyd_argv.append("--skip-md")
        if args.skip_xlsx:
            pyd_argv.append("--skip-xlsx")
        if args.write_json:
            pyd_argv.append("--write-json")
        m(pyd_argv)
    elif args.command == "compare":
        from evaluation.compare import main as m
        m(["--baseline", args.baseline, "--candidate", args.candidate])
    elif args.command == "list-runs":
        from evaluation.compare import main as m
        m(["--list"])


if __name__ == "__main__":
    main()
