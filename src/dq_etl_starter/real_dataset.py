from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import pandas as pd

ONLINE_RETAIL_SOURCE_NAME = "UCI Online Retail"
ONLINE_RETAIL_DATASET_ID = "uci_online_retail"
ONLINE_RETAIL_SOURCE_URL = "https://archive.ics.uci.edu/dataset/352/online%2Bretail"
ONLINE_RETAIL_CITATION = (
    "Chen, D. (2015). Online Retail [Dataset]. "
    "UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33."
)
ONLINE_RETAIL_LICENSE = "Creative Commons Attribution 4.0 International (CC BY 4.0)"

ONLINE_RETAIL_REQUIRED_COLUMNS = [
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
]

ONLINE_RETAIL_COLUMN_MAPPING = {
    "InvoiceNo": "invoice_no",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_date",
    "UnitPrice": "unit_price",
    "CustomerID": "customer_id",
    "Country": "country",
}

ONLINE_RETAIL_NORMALIZED_COLUMNS = [
    "invoice_no",
    "stock_code",
    "description",
    "quantity",
    "invoice_date",
    "unit_price",
    "customer_id",
    "country",
    "revenue",
    "is_cancellation",
    "source_dataset",
]

REAL_DATASET_SUMMARY_FILES = {
    "revenue_by_country": "summary/revenue_by_country.csv",
    "revenue_by_month": "summary/revenue_by_month.csv",
    "cancellation_summary": "summary/cancellation_summary.csv",
    "missing_customer_summary": "summary/missing_customer_summary.csv",
}


def read_online_retail_file(path: str | Path) -> pd.DataFrame:
    """Read a local UCI Online Retail file.

    The repository intentionally does not download or redistribute the raw
    dataset. Users should place the official xlsx/csv file under data/external/
    and pass the local path to this helper or to the preparation script.
    """

    input_path = Path(path)
    if not input_path.exists():
        raise FileNotFoundError(f"Raw dataset file not found: {input_path}")

    suffix = input_path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(input_path)
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(input_path)

    raise ValueError(
        "Unsupported file type for UCI Online Retail dataset. "
        "Use a local .xlsx, .xls, or .csv file."
    )


def validate_online_retail_columns(df: pd.DataFrame) -> None:
    """Validate that the raw dataset contains the expected UCI columns."""

    missing = [
        column for column in ONLINE_RETAIL_REQUIRED_COLUMNS if column not in df.columns
    ]
    if missing:
        raise ValueError(
            "Missing required UCI Online Retail columns: " + ", ".join(missing)
        )


def _clean_text_value(value: object) -> object:
    if pd.isna(value):
        return pd.NA
    return str(value).strip()


def _clean_customer_id(value: object) -> object:
    if pd.isna(value):
        return pd.NA
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            return pd.NA
        if stripped.endswith(".0") and stripped[:-2].isdigit():
            return stripped[:-2]
        return stripped
    try:
        as_float = float(value)
    except (TypeError, ValueError):
        return str(value).strip()
    if pd.isna(as_float):
        return pd.NA
    if as_float.is_integer():
        return str(int(as_float))
    return str(value).strip()


def _format_datetime_series(series: pd.Series) -> pd.Series:
    parsed = pd.to_datetime(series, errors="coerce", format="mixed")
    formatted = parsed.dt.strftime("%Y-%m-%d %H:%M:%S")
    return formatted.where(parsed.notna(), pd.NA)


def normalize_online_retail_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Select and rename UCI Online Retail columns to project-friendly names."""

    validate_online_retail_columns(df)
    normalized = df[ONLINE_RETAIL_REQUIRED_COLUMNS].rename(
        columns=ONLINE_RETAIL_COLUMN_MAPPING
    )
    normalized = normalized.copy()

    for column in ["invoice_no", "stock_code", "description", "country"]:
        normalized[column] = normalized[column].map(_clean_text_value)

    normalized["customer_id"] = normalized["customer_id"].map(_clean_customer_id)
    normalized["quantity"] = pd.to_numeric(normalized["quantity"], errors="coerce")
    normalized["unit_price"] = pd.to_numeric(normalized["unit_price"], errors="coerce")
    normalized["invoice_date"] = _format_datetime_series(normalized["invoice_date"])

    return normalized


def derive_online_retail_fields(df: pd.DataFrame) -> pd.DataFrame:
    """Derive revenue, cancellation flag, and source dataset fields."""

    result = df.copy()
    result["quantity"] = pd.to_numeric(result["quantity"], errors="coerce")
    result["unit_price"] = pd.to_numeric(result["unit_price"], errors="coerce")
    result["revenue"] = (result["quantity"] * result["unit_price"]).round(2)

    invoice_no = result["invoice_no"].fillna("").astype(str).str.upper()
    result["is_cancellation"] = invoice_no.str.startswith("C") | (
        result["quantity"] < 0
    )
    result["source_dataset"] = ONLINE_RETAIL_DATASET_ID

    return result[ONLINE_RETAIL_NORMALIZED_COLUMNS]


def prepare_online_retail_dataset(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Run the full local preparation step for the UCI Online Retail dataset."""

    normalized = normalize_online_retail_columns(raw_df)
    return derive_online_retail_fields(normalized)


def build_online_retail_issue_summary(df: pd.DataFrame) -> dict[str, Any]:
    """Build practical retail data quality counters for the normalized dataset."""

    required_columns = set(ONLINE_RETAIL_NORMALIZED_COLUMNS)
    missing_columns = sorted(required_columns - set(df.columns))

    quantity = pd.to_numeric(df.get("quantity", pd.Series(dtype="float64")), errors="coerce")
    unit_price = pd.to_numeric(
        df.get("unit_price", pd.Series(dtype="float64")), errors="coerce"
    )
    invoice_dates = pd.to_datetime(
        df.get("invoice_date", pd.Series(dtype="object")), errors="coerce", format="mixed"
    )
    customer_id = df.get("customer_id", pd.Series(dtype="object"))
    description = df.get("description", pd.Series(dtype="object"))

    if "is_cancellation" in df.columns:
        cancellation_rows = int(df["is_cancellation"].fillna(False).astype(bool).sum())
    elif "invoice_no" in df.columns:
        invoice_no = df["invoice_no"].fillna("").astype(str).str.upper()
        cancellation_rows = int((invoice_no.str.startswith("C") | (quantity < 0)).sum())
    else:
        cancellation_rows = 0

    row_count = int(len(df))
    return {
        "row_count": row_count,
        "column_count": int(len(df.columns)),
        "missing_required_columns": missing_columns,
        "missing_customer_id_count": int(customer_id.isna().sum())
        if len(customer_id) else 0,
        "missing_description_count": int(description.isna().sum())
        if len(description) else 0,
        "cancellation_row_count": cancellation_rows,
        "quantity_le_zero_count": int((quantity <= 0).sum()),
        "unit_price_le_zero_count": int((unit_price <= 0).sum()),
        "invalid_invoice_date_count": int(invoice_dates.isna().sum()),
        "duplicate_row_count": int(df.duplicated().sum()),
    }


def _analysis_ready_rows(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    result["quantity"] = pd.to_numeric(result["quantity"], errors="coerce")
    result["unit_price"] = pd.to_numeric(result["unit_price"], errors="coerce")
    result["revenue"] = pd.to_numeric(result["revenue"], errors="coerce")
    result["invoice_date"] = pd.to_datetime(
        result["invoice_date"], errors="coerce", format="mixed"
    )
    result["is_cancellation"] = result["is_cancellation"].fillna(False).astype(bool)

    return result[
        result["invoice_date"].notna()
        & ~result["is_cancellation"]
        & (result["quantity"] > 0)
        & (result["unit_price"] > 0)
        & (result["revenue"] > 0)
    ].copy()


def build_real_dataset_summary_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Build lightweight summary outputs for the optional local benchmark."""

    issue_summary = build_online_retail_issue_summary(df)
    analysis_df = _analysis_ready_rows(df)

    if analysis_df.empty:
        revenue_by_country = pd.DataFrame(
            columns=["country", "line_count", "invoice_count", "customer_count", "total_revenue"]
        )
        revenue_by_month = pd.DataFrame(
            columns=["invoice_month", "line_count", "invoice_count", "total_revenue"]
        )
    else:
        revenue_by_country = (
            analysis_df.groupby("country", dropna=False)
            .agg(
                line_count=("invoice_no", "size"),
                invoice_count=("invoice_no", "nunique"),
                customer_count=("customer_id", "nunique"),
                total_revenue=("revenue", "sum"),
            )
            .reset_index()
            .sort_values("total_revenue", ascending=False)
        )
        revenue_by_country["total_revenue"] = revenue_by_country[
            "total_revenue"
        ].round(2)

        analysis_df["invoice_month"] = analysis_df["invoice_date"].dt.to_period("M").astype(str)
        revenue_by_month = (
            analysis_df.groupby("invoice_month")
            .agg(
                line_count=("invoice_no", "size"),
                invoice_count=("invoice_no", "nunique"),
                total_revenue=("revenue", "sum"),
            )
            .reset_index()
            .sort_values("invoice_month")
        )
        revenue_by_month["total_revenue"] = revenue_by_month["total_revenue"].round(2)

    row_count = max(issue_summary["row_count"], 1)
    cancellation_summary = pd.DataFrame(
        [
            {
                "dataset_name": ONLINE_RETAIL_DATASET_ID,
                "row_count": issue_summary["row_count"],
                "cancellation_row_count": issue_summary["cancellation_row_count"],
                "non_cancellation_row_count": issue_summary["row_count"]
                - issue_summary["cancellation_row_count"],
                "cancellation_rate": round(
                    issue_summary["cancellation_row_count"] / row_count, 4
                ),
                "quantity_le_zero_count": issue_summary["quantity_le_zero_count"],
                "unit_price_le_zero_count": issue_summary["unit_price_le_zero_count"],
            }
        ]
    )

    if "country" in df.columns and "customer_id" in df.columns:
        missing_customer_summary = (
            df.assign(customer_id_missing=df["customer_id"].isna())
            .groupby("country", dropna=False)
            .agg(
                row_count=("customer_id_missing", "size"),
                missing_customer_id_count=("customer_id_missing", "sum"),
            )
            .reset_index()
            .sort_values("missing_customer_id_count", ascending=False)
        )
        missing_customer_summary["missing_customer_id_rate"] = (
            missing_customer_summary["missing_customer_id_count"]
            / missing_customer_summary["row_count"].replace(0, pd.NA)
        ).fillna(0).round(4)
    else:
        missing_customer_summary = pd.DataFrame(
            columns=[
                "country",
                "row_count",
                "missing_customer_id_count",
                "missing_customer_id_rate",
            ]
        )

    return {
        "revenue_by_country": revenue_by_country,
        "revenue_by_month": revenue_by_month,
        "cancellation_summary": cancellation_summary,
        "missing_customer_summary": missing_customer_summary,
    }


def write_real_dataset_summary_tables(
    tables: dict[str, pd.DataFrame], output_dir: str | Path
) -> dict[str, str]:
    """Write benchmark summary tables under output_dir/summary."""

    output_root = Path(output_dir)
    written: dict[str, str] = {}
    for table_name, relative_path in REAL_DATASET_SUMMARY_FILES.items():
        if table_name not in tables:
            continue
        output_path = output_root / relative_path
        output_path.parent.mkdir(parents=True, exist_ok=True)
        tables[table_name].to_csv(output_path, index=False)
        written[table_name] = str(output_path)
    return written


def load_quality_report_metrics(path: str | Path | None) -> dict[str, Any]:
    """Load selected metrics from an existing CLI quality_report.json file."""

    if path is None:
        return {}
    report_path = Path(path)
    if not report_path.exists():
        return {}

    data = json.loads(report_path.read_text(encoding="utf-8"))
    return {
        "dataset_name": data.get("dataset_name"),
        "row_count_raw": data.get("row_count_raw"),
        "row_count_cleaned": data.get("row_count_cleaned"),
        "column_count": data.get("column_count"),
        "duplicate_row_count": data.get("duplicate_row_count"),
        "validation_issue_count": len(data.get("issues", [])),
        "missing_values_by_column": data.get("missing_values_by_column", {}),
        "output_files": data.get("output_files", {}),
    }


def write_real_dataset_benchmark_report(
    output_path: str | Path,
    *,
    dataset_name: str,
    normalized_input: str | Path,
    issue_summary: dict[str, Any],
    quality_report_metrics: dict[str, Any] | None = None,
    output_files: dict[str, str] | None = None,
    preparation_runtime_seconds: float | None = None,
    cli_runtime_seconds: float | None = None,
    benchmark_runtime_seconds: float | None = None,
) -> Path:
    """Write a Markdown report for local real dataset benchmark evidence."""

    quality_report_metrics = quality_report_metrics or {}
    output_files = output_files or {}

    lines: list[str] = []
    lines.append(f"# v0.7 Real Dataset Benchmark Report: {dataset_name}")
    lines.append("")
    lines.append("## Scope")
    lines.append("")
    lines.append(
        "This report is local portfolio evidence for a repeatable data quality "
        "workflow. It is not a benchmark leaderboard, a universal performance "
        "claim, or a production retail analytics platform."
    )
    lines.append("")
    lines.append("## Dataset source")
    lines.append("")
    lines.append(f"- Source: {ONLINE_RETAIL_SOURCE_NAME}")
    lines.append(f"- Source page: {ONLINE_RETAIL_SOURCE_URL}")
    lines.append(f"- Citation: {ONLINE_RETAIL_CITATION}")
    lines.append(f"- License note: {ONLINE_RETAIL_LICENSE}")
    lines.append("- Access method: manual download from the official source")
    lines.append(
        "- Redistribution note: this repository does not redistribute the full raw dataset"
    )
    lines.append("")
    lines.append("## Input and row counts")
    lines.append("")
    lines.append(f"- Normalized input: `{normalized_input}`")
    lines.append(f"- Normalized row count: `{issue_summary.get('row_count', 0)}`")
    lines.append(f"- Normalized column count: `{issue_summary.get('column_count', 0)}`")
    lines.append(
        f"- Cleaned row count from CLI quality report: `"
        f"{quality_report_metrics.get('row_count_cleaned', 'not available')}`"
    )
    lines.append("")
    lines.append("## Practical data quality counters")
    lines.append("")
    lines.append(
        f"- Missing required normalized columns: "
        f"`{issue_summary.get('missing_required_columns', [])}`"
    )
    lines.append(
        f"- Missing customer ID rows: "
        f"`{issue_summary.get('missing_customer_id_count', 0)}`"
    )
    lines.append(
        f"- Missing description rows: "
        f"`{issue_summary.get('missing_description_count', 0)}`"
    )
    lines.append(
        f"- Cancellation rows: `{issue_summary.get('cancellation_row_count', 0)}`"
    )
    lines.append(
        f"- Quantity <= 0 rows: `{issue_summary.get('quantity_le_zero_count', 0)}`"
    )
    lines.append(
        f"- Unit price <= 0 rows: `{issue_summary.get('unit_price_le_zero_count', 0)}`"
    )
    lines.append(
        f"- Invalid invoice date rows: `{issue_summary.get('invalid_invoice_date_count', 0)}`"
    )
    lines.append(f"- Duplicate rows: `{issue_summary.get('duplicate_row_count', 0)}`")
    if quality_report_metrics:
        lines.append(
            f"- Validation issues from CLI quality report: "
            f"`{quality_report_metrics.get('validation_issue_count', 0)}`"
        )
    lines.append("")
    lines.append("## Runtime")
    lines.append("")
    lines.append(
        f"- Preparation runtime seconds: "
        f"`{_format_runtime(preparation_runtime_seconds)}`"
    )
    lines.append(f"- CLI workflow runtime seconds: `{_format_runtime(cli_runtime_seconds)}`")
    lines.append(
        f"- Benchmark summary runtime seconds: "
        f"`{_format_runtime(benchmark_runtime_seconds)}`"
    )
    lines.append("")
    lines.append("## Output files")
    lines.append("")
    if output_files:
        for name, path in output_files.items():
            lines.append(f"- {name}: `{path}`")
    else:
        lines.append("- No output files were recorded.")
    lines.append("")
    lines.append("## Local machine note")
    lines.append("")
    lines.append(
        "Runtime values depend on local CPU, disk, Python version, dependency "
        "versions, and whether the source file is xlsx or csv. Treat these "
        "numbers as local evidence only."
    )
    lines.append("")
    lines.append("## Limitations")
    lines.append("")
    lines.append("- The raw dataset must be obtained from the official source by the user.")
    lines.append("- The full raw, normalized, and cleaned datasets are local artifacts.")
    lines.append("- The workflow does not perform production scheduling or orchestration.")
    lines.append("- The workflow does not use Airflow, dbt, Snowflake, Databricks, or PySpark.")
    lines.append("- The workflow does not call an LLM API, train a model, or build a RAG system.")
    lines.append("")
    lines.append(
        "These benchmark numbers are local portfolio evidence, not universal performance claims."
    )
    lines.append("")

    report_path = Path(output_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path


def _format_runtime(value: float | None) -> str:
    if value is None:
        return "not measured"
    return f"{value:.3f}"


def validate_real_dataset_outputs(output_files: dict[str, str]) -> None:
    """Validate that expected real dataset benchmark output files exist."""

    missing = [name for name, path in output_files.items() if not Path(path).exists()]
    if missing:
        raise FileNotFoundError(
            "Missing expected real dataset output files: " + ", ".join(missing)
        )


def measure_runtime_seconds(start: float) -> float:
    """Return elapsed seconds from a time.perf_counter() start value."""

    return round(time.perf_counter() - start, 3)
