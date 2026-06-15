from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from dq_etl_starter.real_dataset import (
    build_online_retail_issue_summary,
    build_real_dataset_summary_tables,
    load_quality_report_metrics,
    validate_real_dataset_outputs,
    write_real_dataset_benchmark_report,
    write_real_dataset_summary_tables,
)


def _normalized_online_retail_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "invoice_no": ["536365", "C536366", "536367", "536367"],
            "stock_code": ["85123A", "71053", "84406B", "84406B"],
            "description": ["WHITE HANGING HEART", "LANTERN", None, None],
            "quantity": [6, -1, 0, 0],
            "invoice_date": [
                "2010-12-01 08:26:00",
                "2010-12-01 08:28:00",
                "bad-date",
                "bad-date",
            ],
            "unit_price": [2.55, 3.39, 0.0, 0.0],
            "customer_id": ["17850", None, "17851", "17851"],
            "country": ["United Kingdom", "United Kingdom", "France", "France"],
            "revenue": [15.30, -3.39, 0.0, 0.0],
            "is_cancellation": [False, True, False, False],
            "source_dataset": ["uci_online_retail"] * 4,
        }
    )


def test_build_real_dataset_summary_tables() -> None:
    tables = build_real_dataset_summary_tables(_normalized_online_retail_df())

    assert set(tables) == {
        "revenue_by_country",
        "revenue_by_month",
        "cancellation_summary",
        "missing_customer_summary",
    }
    assert {"country", "line_count", "total_revenue"}.issubset(
        tables["revenue_by_country"].columns
    )
    assert {"invoice_month", "line_count", "total_revenue"}.issubset(
        tables["revenue_by_month"].columns
    )
    assert tables["cancellation_summary"].loc[0, "cancellation_row_count"] == 1


def test_write_real_dataset_summary_tables(tmp_path: Path) -> None:
    tables = build_real_dataset_summary_tables(_normalized_online_retail_df())
    output_files = write_real_dataset_summary_tables(tables, tmp_path)

    assert Path(output_files["revenue_by_country"]).exists()
    assert Path(output_files["revenue_by_month"]).exists()
    assert Path(output_files["cancellation_summary"]).exists()
    assert Path(output_files["missing_customer_summary"]).exists()


def test_write_real_dataset_benchmark_report(tmp_path: Path) -> None:
    df = _normalized_online_retail_df()
    issue_summary = build_online_retail_issue_summary(df)
    report_path = write_real_dataset_benchmark_report(
        tmp_path / "benchmark_report.md",
        dataset_name="uci_online_retail",
        normalized_input="data/output/real_dataset/online_retail_normalized.csv",
        issue_summary=issue_summary,
        quality_report_metrics={
            "row_count_cleaned": 3,
            "validation_issue_count": 2,
        },
        output_files={
            "quality_report_json": "data/output/real_dataset/run/quality_report.json"
        },
        preparation_runtime_seconds=1.234,
        cli_runtime_seconds=2.345,
        benchmark_runtime_seconds=0.123,
    )

    content = report_path.read_text(encoding="utf-8")
    assert report_path.exists()
    assert "v0.7 Real Dataset Benchmark Report" in content
    assert "Missing customer ID rows" in content
    assert "local portfolio evidence" in content
    assert "not universal performance claims" in content
    assert "quality_report_json" in content


def test_load_quality_report_metrics(tmp_path: Path) -> None:
    report_path = tmp_path / "quality_report.json"
    report_path.write_text(
        """
        {
          "dataset_name": "online_retail",
          "row_count_raw": 4,
          "row_count_cleaned": 3,
          "column_count": 11,
          "duplicate_row_count": 1,
          "issues": [{"code": "INVALID_DATE"}],
          "missing_values_by_column": {"customer_id": 1},
          "output_files": {"cleaned_csv": "cleaned_online_retail.csv"}
        }
        """,
        encoding="utf-8",
    )

    metrics = load_quality_report_metrics(report_path)

    assert metrics["dataset_name"] == "online_retail"
    assert metrics["row_count_cleaned"] == 3
    assert metrics["validation_issue_count"] == 1
    assert metrics["missing_values_by_column"] == {"customer_id": 1}


def test_validate_real_dataset_outputs_accepts_existing_files(tmp_path: Path) -> None:
    output = tmp_path / "benchmark_report.md"
    output.write_text("# Report\n", encoding="utf-8")

    validate_real_dataset_outputs({"benchmark_report_md": str(output)})


def test_validate_real_dataset_outputs_detects_missing_files(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="benchmark_report_md"):
        validate_real_dataset_outputs({"benchmark_report_md": str(tmp_path / "missing.md")})
