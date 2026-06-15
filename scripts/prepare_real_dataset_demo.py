from __future__ import annotations

import argparse
import time
from pathlib import Path

from dq_etl_starter.real_dataset import (
    ONLINE_RETAIL_SOURCE_NAME,
    build_online_retail_issue_summary,
    prepare_online_retail_dataset,
    read_online_retail_file,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Prepare a local UCI Online Retail file for the v0.7 real dataset benchmark."
    )
    parser.add_argument(
        "--raw-input",
        required=True,
        help="Local path to the manually downloaded UCI Online Retail xlsx/csv file.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Output path for the normalized CSV file.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    raw_input = Path(args.raw_input)
    output = Path(args.output)

    started = time.perf_counter()
    raw_df = read_online_retail_file(raw_input)
    normalized_df = prepare_online_retail_dataset(raw_df)
    output.parent.mkdir(parents=True, exist_ok=True)
    normalized_df.to_csv(output, index=False)
    runtime_seconds = time.perf_counter() - started

    issue_summary = build_online_retail_issue_summary(normalized_df)

    print("v0.7 real dataset preparation completed")
    print("")
    print(f"Dataset: {ONLINE_RETAIL_SOURCE_NAME}")
    print(f"Raw input: {raw_input}")
    print(f"Output: {output}")
    print("")
    print(f"Rows read: {len(raw_df):,}")
    print("Columns selected: 8")
    print(f"Rows written: {len(normalized_df):,}")
    print(f"Runtime seconds: {runtime_seconds:.3f}")
    print("")
    print("Derived fields:")
    print("- revenue")
    print("- is_cancellation")
    print("- source_dataset")
    print("")
    print("Practical data quality counters:")
    print(f"- Missing customer ID rows: {issue_summary['missing_customer_id_count']:,}")
    print(f"- Missing description rows: {issue_summary['missing_description_count']:,}")
    print(f"- Cancellation rows: {issue_summary['cancellation_row_count']:,}")
    print(f"- Quantity <= 0 rows: {issue_summary['quantity_le_zero_count']:,}")
    print(f"- Unit price <= 0 rows: {issue_summary['unit_price_le_zero_count']:,}")
    print(f"- Duplicate rows: {issue_summary['duplicate_row_count']:,}")
    print("")
    print("Scope note:")
    print("No raw dataset was committed.")
    print("No external download was required during the workflow.")
    print("This is an optional local benchmark demo.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
