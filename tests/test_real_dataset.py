from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from dq_etl_starter.real_dataset import (
    ONLINE_RETAIL_NORMALIZED_COLUMNS,
    build_online_retail_issue_summary,
    derive_online_retail_fields,
    normalize_online_retail_columns,
    prepare_online_retail_dataset,
    read_online_retail_file,
    validate_online_retail_columns,
)


def _raw_online_retail_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "InvoiceNo": ["536365", "C536366", "536367", "536367"],
            "StockCode": ["85123A", "71053", "84406B", "84406B"],
            "Description": [" WHITE HANGING HEART ", "LANTERN", None, None],
            "Quantity": [6, -1, 0, 0],
            "InvoiceDate": [
                "2010-12-01 08:26:00",
                "2010-12-01 08:28:00",
                "bad-date",
                "bad-date",
            ],
            "UnitPrice": [2.55, 3.39, 0.0, 0.0],
            "CustomerID": [17850.0, None, "17851.0", "17851.0"],
            "Country": ["United Kingdom", "United Kingdom", "France", "France"],
        }
    )


def test_validate_online_retail_columns_accepts_required_columns() -> None:
    validate_online_retail_columns(_raw_online_retail_df())


def test_validate_online_retail_columns_rejects_missing_columns() -> None:
    df = _raw_online_retail_df().drop(columns=["InvoiceNo"])
    with pytest.raises(ValueError, match="InvoiceNo"):
        validate_online_retail_columns(df)


def test_normalize_online_retail_columns() -> None:
    normalized = normalize_online_retail_columns(_raw_online_retail_df())

    assert list(normalized.columns) == [
        "invoice_no",
        "stock_code",
        "description",
        "quantity",
        "invoice_date",
        "unit_price",
        "customer_id",
        "country",
    ]
    assert normalized.loc[0, "description"] == "WHITE HANGING HEART"
    assert normalized.loc[0, "customer_id"] == "17850"
    assert normalized.loc[2, "customer_id"] == "17851"


def test_derive_revenue_and_cancellation_flags() -> None:
    normalized = normalize_online_retail_columns(_raw_online_retail_df())
    prepared = derive_online_retail_fields(normalized)

    assert list(prepared.columns) == ONLINE_RETAIL_NORMALIZED_COLUMNS
    assert prepared.loc[0, "revenue"] == 15.30
    assert prepared.loc[0, "is_cancellation"] is False or prepared.loc[0, "is_cancellation"] == False
    assert prepared.loc[1, "is_cancellation"] is True or prepared.loc[1, "is_cancellation"] == True
    assert prepared.loc[1, "source_dataset"] == "uci_online_retail"


def test_prepare_online_retail_dataset_end_to_end() -> None:
    prepared = prepare_online_retail_dataset(_raw_online_retail_df())

    assert list(prepared.columns) == ONLINE_RETAIL_NORMALIZED_COLUMNS
    assert len(prepared) == 4
    assert prepared["revenue"].tolist()[0] == 15.30


def test_build_online_retail_issue_summary() -> None:
    prepared = prepare_online_retail_dataset(_raw_online_retail_df())
    summary = build_online_retail_issue_summary(prepared)

    assert summary["row_count"] == 4
    assert summary["missing_customer_id_count"] == 1
    assert summary["missing_description_count"] == 2
    assert summary["cancellation_row_count"] == 1
    assert summary["quantity_le_zero_count"] == 3
    assert summary["unit_price_le_zero_count"] == 2
    assert summary["invalid_invoice_date_count"] == 2
    assert summary["duplicate_row_count"] == 1


def test_read_online_retail_file_accepts_small_csv(tmp_path: Path) -> None:
    csv_path = tmp_path / "online_retail_small.csv"
    _raw_online_retail_df().to_csv(csv_path, index=False)

    df = read_online_retail_file(csv_path)

    assert len(df) == 4
    assert "InvoiceNo" in df.columns
