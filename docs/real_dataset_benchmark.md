# Real dataset benchmark workflow

v0.7.0 adds an optional real dataset benchmark workflow. The default sample workflow remains lightweight and unchanged.

The goal is to show that the project is not limited to toy sample data. It can process a public retail/e-commerce-style dataset locally, map external columns into a normalized schema, reuse the existing CLI validation and cleaning workflow, export reporting-ready outputs, and generate benchmark evidence without committing large raw datasets.

This is not a big data platform, a production retail analytics system, a benchmark leaderboard, or a public dataset redistribution repository.

## Recommended dataset

The recommended v0.7.0 dataset is UCI Online Retail.

- Source page: <https://archive.ics.uci.edu/dataset/352/online%2Bretail>
- Local file expected by this guide: `data/external/online_retail.xlsx`
- Citation: Chen, D. (2015). Online Retail [Dataset]. UCI Machine Learning Repository. <https://doi.org/10.24432/C5BW33>
- License note: Creative Commons Attribution 4.0 International (CC BY 4.0)

Why this dataset:

- it is retail/e-commerce adjacent;
- it is transactional and order-line shaped;
- it fits an invoice/order cleaning workflow;
- it includes fields that map naturally into a small reporting-ready schema;
- it supports practical data quality checks such as cancellations, missing customer IDs, missing descriptions, non-positive quantities, non-positive unit prices, invalid dates, and duplicate lines.

## What is kept out of Git

Do not commit the raw dataset or full generated real dataset outputs.

These paths are intentionally local-only:

```text
data/external/
data/raw/public/
data/output/real_dataset/
```

The repository should only keep scripts, schema files, tests, documentation, and screenshots.

## Step 1: manually download the dataset

Download the UCI Online Retail dataset from the official source page and place it at:

```text
data/external/online_retail.xlsx
```

The project does not automatically download the dataset by default.

## Step 2: prepare the normalized dataset

macOS / Linux:

```bash
python scripts/prepare_real_dataset_demo.py \
  --raw-input data/external/online_retail.xlsx \
  --output data/output/real_dataset/online_retail_normalized.csv
```

Windows PowerShell:

```powershell
python scripts/prepare_real_dataset_demo.py `
  --raw-input data/external/online_retail.xlsx `
  --output data/output/real_dataset/online_retail_normalized.csv
```

This script:

- reads the local xlsx/csv file;
- validates the expected source columns;
- maps UCI columns into project-friendly `snake_case` columns;
- derives `revenue`;
- derives `is_cancellation`;
- adds `source_dataset` for lineage;
- writes `data/output/real_dataset/online_retail_normalized.csv`.

Normalized output columns:

```text
invoice_no
stock_code
description
quantity
invoice_date
unit_price
customer_id
country
revenue
is_cancellation
source_dataset
```

## Step 3: run the existing CLI workflow

The normalized dataset is intentionally passed through the existing CLI workflow. This keeps the CLI as the source of truth.

macOS / Linux:

```bash
python -m dq_etl_starter.cli run \
  --input data/output/real_dataset/online_retail_normalized.csv \
  --input-type csv \
  --schema data/expected/online_retail_schema.json \
  --output-dir data/output/real_dataset/run \
  --db-target sqlite \
  --table-name cleaned_online_retail
```

Windows PowerShell:

```powershell
python -m dq_etl_starter.cli run `
  --input data/output/real_dataset/online_retail_normalized.csv `
  --input-type csv `
  --schema data/expected/online_retail_schema.json `
  --output-dir data/output/real_dataset/run `
  --db-target sqlite `
  --table-name cleaned_online_retail
```

Expected local outputs:

```text
data/output/real_dataset/run/cleaned_online_retail.csv
data/output/real_dataset/run/etl_output.sqlite
data/output/real_dataset/run/quality_report.md
data/output/real_dataset/run/quality_report.json
```

## Step 4: generate the benchmark report and summary outputs

macOS / Linux:

```bash
python scripts/run_real_dataset_benchmark.py \
  --normalized-input data/output/real_dataset/online_retail_normalized.csv \
  --quality-report data/output/real_dataset/run/quality_report.json \
  --output-dir data/output/real_dataset \
  --dataset-name uci_online_retail
```

Windows PowerShell:

```powershell
python scripts/run_real_dataset_benchmark.py `
  --normalized-input data/output/real_dataset/online_retail_normalized.csv `
  --quality-report data/output/real_dataset/run/quality_report.json `
  --output-dir data/output/real_dataset `
  --dataset-name uci_online_retail
```

Expected local outputs:

```text
data/output/real_dataset/benchmark_report.md
data/output/real_dataset/summary/revenue_by_country.csv
data/output/real_dataset/summary/revenue_by_month.csv
data/output/real_dataset/summary/cancellation_summary.csv
data/output/real_dataset/summary/missing_customer_summary.csv
```

## Output file meanings

| Output | Meaning |
|---|---|
| `online_retail_normalized.csv` | Local normalized dataset after source column mapping and derived fields. |
| `run/quality_report.md` | Existing Markdown data quality report from the CLI workflow. |
| `run/quality_report.json` | Machine-readable quality report from the CLI workflow. |
| `run/etl_output.sqlite` | SQLite export created by the existing CLI workflow. |
| `benchmark_report.md` | Local benchmark evidence with row counts, issue counters, runtime notes, output file paths, limitations, and redistribution notes. |
| `summary/revenue_by_country.csv` | Lightweight revenue summary grouped by country, excluding cancellation and non-positive sales rows. |
| `summary/revenue_by_month.csv` | Lightweight revenue summary grouped by invoice month, excluding cancellation and non-positive sales rows. |
| `summary/cancellation_summary.csv` | Cancellation and non-positive row summary. |
| `summary/missing_customer_summary.csv` | Missing customer ID summary by country. |

## How to interpret the benchmark report

The benchmark report is designed for local evidence. It should answer:

- how many rows were normalized;
- how many rows reached the CLI quality workflow;
- how many duplicate lines were detected;
- how many cancellation rows were identified;
- how many customer IDs or descriptions were missing;
- whether invoice dates, quantities, and prices can be validated;
- what files were produced;
- what limitations apply.

These benchmark numbers are local portfolio evidence, not universal performance claims.

Runtime can change depending on:

- local CPU and disk speed;
- Python and dependency versions;
- whether the raw file is xlsx or csv;
- antivirus or file indexing behavior on the local machine;
- operating system.

## Common troubleshooting

### File not found

Confirm that the raw dataset exists at:

```text
data/external/online_retail.xlsx
```

### Missing required UCI columns

Confirm that the file is the official UCI Online Retail file and that the columns include:

```text
InvoiceNo
StockCode
Description
Quantity
InvoiceDate
UnitPrice
CustomerID
Country
```

### Excel read error

Install dependencies again:

```bash
pip install -r requirements.txt
pip install -e .
```

The project already uses `openpyxl` for Excel input support.

### Very slow xlsx read

The xlsx source file can be slower than csv. If needed, convert it locally to csv and run:

```bash
python scripts/prepare_real_dataset_demo.py \
  --raw-input data/external/online_retail.csv \
  --output data/output/real_dataset/online_retail_normalized.csv
```

### Accidental local output in Git status

The real dataset output directory should be ignored. Check `.gitignore` for:

```text
data/external/
data/raw/public/
data/output/real_dataset/
```

## Screenshot checklist

Recommended screenshots for v0.7.0:

```text
screenshots/22_real_dataset_source_note.png
screenshots/23_real_dataset_prepare_run.png
screenshots/24_real_dataset_etl_run.png
screenshots/25_real_dataset_quality_report.png
screenshots/26_real_dataset_benchmark_report.png
screenshots/27_real_dataset_summary_outputs.png
```

Do not capture secrets, private data, client data, local personal paths, or large raw data tables.

## Future advanced dataset note

Olist Brazilian E-Commerce Public Dataset may be useful as a future advanced multi-table case study. It is not part of the default v0.7.0 workflow because v0.7.0 should remain single-table, local, optional, and easy to reproduce.
