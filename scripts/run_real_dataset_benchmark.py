from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd

from dq_etl_starter.real_dataset import (
    build_online_retail_issue_summary,
    build_real_dataset_summary_tables,
    load_quality_report_metrics,
    validate_real_dataset_outputs,
    write_real_dataset_benchmark_report,
    write_real_dataset_summary_tables,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate v0.7 local benchmark evidence for a normalized real retail dataset."
    )
    parser.add_argument(
        "--normalized-input",
        required=True,
        help="Path to the normalized real dataset CSV produced by prepare_real_dataset_demo.py.",
    )
    parser.add_argument(
        "--quality-report",
        required=False,
        default=None,
        help="Optional path to quality_report.json produced by the existing CLI workflow.",
    )
    parser.add_argument(
        "--output-dir",
        required=True,
        help="Output directory for benchmark_report.md and summary CSV files.",
    )
    parser.add_argument(
        "--dataset-name",
        default="uci_online_retail",
        help="Dataset name to display in the benchmark report.",
    )
    parser.add_argument(
        "--preparation-runtime-seconds",
        type=float,
        default=None,
        help="Optional measured runtime from the preparation step.",
    )
    parser.add_argument(
        "--cli-runtime-seconds",
        type=float,
        default=None,
        help="Optional measured runtime from the existing CLI workflow step.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    normalized_input = Path(args.normalized_input)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    started = time.perf_counter()
    df = pd.read_csv(normalized_input)
    issue_summary = build_online_retail_issue_summary(df)
    tables = build_real_dataset_summary_tables(df)
    summary_files = write_real_dataset_summary_tables(tables, output_dir)
    quality_report_metrics = load_quality_report_metrics(args.quality_report)
    benchmark_runtime_seconds = time.perf_counter() - started

    benchmark_report_path = output_dir / "benchmark_report.md"
    output_files = {
        "normalized_input_csv": str(normalized_input),
        "benchmark_report_md": str(benchmark_report_path),
        **summary_files,
    }
    if args.quality_report:
        output_files["quality_report_json"] = str(args.quality_report)

    write_real_dataset_benchmark_report(
        benchmark_report_path,
        dataset_name=args.dataset_name,
        normalized_input=normalized_input,
        issue_summary=issue_summary,
        quality_report_metrics=quality_report_metrics,
        output_files=output_files,
        preparation_runtime_seconds=args.preparation_runtime_seconds,
        cli_runtime_seconds=args.cli_runtime_seconds,
        benchmark_runtime_seconds=benchmark_runtime_seconds,
    )

    validate_real_dataset_outputs(
        {name: path for name, path in output_files.items() if name != "normalized_input_csv"}
    )

    print("v0.7 real dataset benchmark completed")
    print("")
    print(f"Dataset: {args.dataset_name}")
    print(f"Normalized input: {normalized_input}")
    print(f"Output directory: {output_dir}")
    print(f"Benchmark report: {benchmark_report_path}")
    print("")
    print("Summary outputs:")
    for name, path in summary_files.items():
        print(f"- {name}: {path}")
    print("")
    print("Practical data quality counters:")
    print(f"- Normalized rows: {issue_summary['row_count']:,}")
    print(f"- Missing customer ID rows: {issue_summary['missing_customer_id_count']:,}")
    print(f"- Missing description rows: {issue_summary['missing_description_count']:,}")
    print(f"- Cancellation rows: {issue_summary['cancellation_row_count']:,}")
    print(f"- Quantity <= 0 rows: {issue_summary['quantity_le_zero_count']:,}")
    print(f"- Unit price <= 0 rows: {issue_summary['unit_price_le_zero_count']:,}")
    print(f"- Duplicate rows: {issue_summary['duplicate_row_count']:,}")
    print("")
    print("Scope note:")
    print("These benchmark numbers are local portfolio evidence, not universal performance claims.")
    print("No raw dataset or full cleaned real dataset should be committed.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
