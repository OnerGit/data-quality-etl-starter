# Data Quality ETL Starter

Small teams often receive messy CSV, Excel, JSON, or API-style data before reporting. This project shows how to turn those inputs into a repeatable Python workflow that validates, cleans, exports, and documents the data quality of each run.

The goal is not to build an enterprise data platform. The goal is to demonstrate a small, practical, testable, and reproducible data workflow that can be understood, run, extended, and adapted.

## What problem this solves

Many small-team data problems are not big data problems. They are repeatability, validation, and handoff problems.

Typical issues include:

- messy CSV or Excel exports from different tools;
- inconsistent column names;
- missing values and duplicate rows;
- invalid email, date, or number formats;
- nested JSON that must become reporting-ready tables;
- API-style JSON responses that need to be flattened and exported;
- manual Excel cleanup repeated every week;
- no data quality report for handoff;
- larger generated test data needed before a workflow can be trusted;
- cleaned files that need to become analytics-ready CSV or Parquet outputs;
- cleaned summary outputs that need to feed lightweight reporting or dashboard preparation;
- cleaned datasets that need to be documented for later BI, ML, or AI workflows;
- public retail-style datasets that need local validation and benchmark evidence without committing large raw files.

## What this project does

This starter workflow can:

- read CSV, Excel, JSON, and mock API data;
- flatten nested JSON into a table;
- normalize column names into stable `snake_case` names;
- validate expected columns and schema rules with Pydantic models;
- detect missing values, duplicate rows, bad email formats, bad dates, and bad numbers;
- clean text values and drop duplicate rows;
- export cleaned CSV output;
- export cleaned data to SQLite by default;
- optionally export cleaned data to PostgreSQL;
- generate Markdown and JSON data quality reports;
- optionally expose the validation workflow through a FastAPI service layer;
- optionally generate larger synthetic order data for validation demos;
- optionally export analytics-ready CSV and Parquet files;
- optionally query Parquet output locally with DuckDB;
- optionally load reporting tables into PostgreSQL for lightweight BI/dashboard preparation;
- optionally explore reporting tables through a local Metabase demo;
- optionally prepare AI-ready data assets without calling an LLM;
- optionally generate a data dictionary, schema profile, validation summary, feature-ready CSV, and embedding-ready text field extract;
- optionally prepare a public retail dataset locally for benchmark evidence;
- optionally generate real dataset benchmark reports and summary outputs without committing raw data;
- run through a CLI, pytest tests, and Docker.

## Example workflow

Default local workflow:

```text
messy CSV / Excel / JSON / mock API
        ↓
read and flatten
        ↓
normalize columns
        ↓
validate expected schema rules
        ↓
clean duplicate rows and text values
        ↓
export cleaned CSV + SQLite / optional PostgreSQL
        ↓
generate data quality report
```

Optional FastAPI validation path:

```text
CSV / Excel / JSON file upload
        ↓
FastAPI /validate endpoint
        ↓
reuse the shared workflow service
        ↓
return quality report JSON
        ↓
optional local report file output
```

Optional analytics-ready path:

```text
generated messy order data
        ↓
existing validation and cleaning logic
        ↓
cleaned CSV
        ↓
cleaned Parquet
        ↓
DuckDB query demo
        ↓
summary CSV tables + benchmark report
```

Optional BI-ready path:

```text
generated messy order data
        ↓
existing validation and cleaning logic
        ↓
analytics-ready order rows
        ↓
PostgreSQL reporting tables
        ↓
lightweight SQL views
        ↓
optional Metabase local dashboard demo
```

Optional AI-ready data preparation path:

```text
generated messy order data
        ↓
existing validation and cleaning logic
        ↓
cleaned orders dataset
        ↓
schema profile JSON
        ↓
data dictionary JSON
        ↓
validation summary JSON
        ↓
feature-ready CSV
        ↓
embedding-ready text field extract
        ↓
AI-ready manifest + summary report
```

Optional real dataset benchmark path:

```text
manually downloaded public retail dataset
        ↓
prepare_real_dataset_demo.py
        ↓
normalized retail transaction CSV
        ↓
existing CLI validation and cleaning workflow
        ↓
quality reports + SQLite export
        ↓
run_real_dataset_benchmark.py
        ↓
benchmark report + summary CSV outputs
```

## Tech stack

- Python
- pandas
- Pydantic
- SQLite
- SQLAlchemy
- optional PostgreSQL export
- optional FastAPI validation service
- optional Parquet export
- optional DuckDB local analytics query demo
- optional PostgreSQL reporting tables and views
- optional Metabase local dashboard demo
- pytest
- Docker

## Project structure

```text
data-quality-etl-starter/
├── data/
│   ├── input/
│   ├── expected/
│   └── output/
├── docs/
│   ├── ai_ready.md
│   ├── api.md
│   ├── analytics.md
│   ├── bi.md
│   ├── data_sources.md
│   ├── limitations.md
│   ├── metabase.md
│   ├── postgres.md
│   └── real_dataset_benchmark.md
├── screenshots/
├── scripts/
│   ├── generate_sample_data.py
│   ├── prepare_real_dataset_demo.py
│   ├── run_ai_ready_demo.py
│   ├── run_analytics_demo.py
│   ├── run_bi_demo.py
│   └── run_real_dataset_benchmark.py
├── src/dq_etl_starter/
│   ├── ai_ready.py
│   ├── api.py
│   ├── analytics.py
│   ├── bi.py
│   ├── cli.py
│   ├── clean.py
│   ├── db.py
│   ├── exporters.py
│   ├── readers.py
│   ├── real_dataset.py
│   ├── report.py
│   ├── services.py
│   └── validate.py
├── tests/
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Quick start

Clone the repository:

```bash
git clone https://github.com/OnerGit/data-quality-etl-starter.git
cd data-quality-etl-starter
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\activate
```

Install dependencies and the local package:

```bash
pip install -r requirements.txt
pip install -e .
```

The editable install step is recommended because the source code uses a `src/` layout.

## Run with sample CSV

```bash
python -m dq_etl_starter.cli run \
  --input data/input/messy_customers.csv \
  --input-type csv \
  --schema data/expected/customer_schema.json \
  --output-dir data/output/csv \
  --db-target sqlite \
  --table-name cleaned_customers
```

Windows PowerShell:

```powershell
python -m dq_etl_starter.cli run `
  --input data/input/messy_customers.csv `
  --input-type csv `
  --schema data/expected/customer_schema.json `
  --output-dir data/output/csv `
  --db-target sqlite `
  --table-name cleaned_customers
```

Expected outputs:

```text
data/output/csv/cleaned_customers.csv
data/output/csv/etl_output.sqlite
data/output/csv/quality_report.md
data/output/csv/quality_report.json
```

## Run with sample Excel

```bash
python -m dq_etl_starter.cli run \
  --input data/input/messy_orders.xlsx \
  --input-type excel \
  --schema data/expected/order_schema.json \
  --output-dir data/output/excel \
  --db-target sqlite \
  --table-name cleaned_orders
```

Windows PowerShell:

```powershell
python -m dq_etl_starter.cli run `
  --input data/input/messy_orders.xlsx `
  --input-type excel `
  --schema data/expected/order_schema.json `
  --output-dir data/output/excel `
  --db-target sqlite `
  --table-name cleaned_orders
```

## Run with nested JSON

```bash
python -m dq_etl_starter.cli run \
  --input data/input/nested_customers.json \
  --input-type json \
  --records-path data.customers \
  --schema data/expected/customer_schema.json \
  --output-dir data/output/json \
  --db-target sqlite \
  --table-name cleaned_customers_json
```

Windows PowerShell:

```powershell
python -m dq_etl_starter.cli run `
  --input data/input/nested_customers.json `
  --input-type json `
  --records-path data.customers `
  --schema data/expected/customer_schema.json `
  --output-dir data/output/json `
  --db-target sqlite `
  --table-name cleaned_customers_json
```

## Run with mock API JSON

```bash
python -m dq_etl_starter.cli run \
  --input data/input/mock_api_orders.json \
  --input-type mock-api \
  --schema data/expected/order_schema.json \
  --output-dir data/output/mock_api \
  --db-target sqlite \
  --table-name cleaned_api_orders
```

Windows PowerShell:

```powershell
python -m dq_etl_starter.cli run `
  --input data/input/mock_api_orders.json `
  --input-type mock-api `
  --schema data/expected/order_schema.json `
  --output-dir data/output/mock_api `
  --db-target sqlite `
  --table-name cleaned_api_orders
```

## Optional PostgreSQL export

SQLite remains the default local workflow. PostgreSQL is optional and is useful when the cleaned output should also be delivered as a database table.

Start local PostgreSQL:

```bash
docker compose up -d postgres
```

Set `DATABASE_URL` and run the CLI:

```bash
DATABASE_URL=postgresql+psycopg://dq_user:dq_password@localhost:5432/dq_demo \
python -m dq_etl_starter.cli run \
  --input data/input/messy_customers.csv \
  --input-type csv \
  --schema data/expected/customer_schema.json \
  --output-dir data/output/postgres \
  --db-target postgres \
  --table-name cleaned_customers
```

Windows PowerShell:

```powershell
$env:DATABASE_URL="postgresql+psycopg://dq_user:dq_password@localhost:5432/dq_demo"
python -m dq_etl_starter.cli run `
  --input data/input/messy_customers.csv `
  --input-type csv `
  --schema data/expected/customer_schema.json `
  --output-dir data/output/postgres `
  --db-target postgres `
  --table-name cleaned_customers
```

See [docs/postgres.md](docs/postgres.md) for full PostgreSQL instructions.

## Optional FastAPI validation service

Start the API service:

```bash
uvicorn dq_etl_starter.api:app --reload
```

Open Swagger UI:

```text
http://127.0.0.1:8000/docs
```

Useful endpoints:

- `GET /health`
- `POST /validate`

The API is a thin wrapper around the shared workflow service. The CLI workflow remains the source of truth.

Docker API run:

```bash
docker run --rm -p 8000:8000 data-quality-etl-starter:0.7.0 \
  uvicorn dq_etl_starter.api:app --host 0.0.0.0 --port 8000
```

See [docs/api.md](docs/api.md) for full API instructions.

## Optional analytics-ready export

v0.4.0 adds a larger generated data and analytics-ready export demo.

It can generate synthetic customer/order-style data, run the existing validation and cleaning logic, export cleaned CSV and Parquet files, query the Parquet output with DuckDB, and produce lightweight summary tables and a benchmark report. This path is useful for showing that the workflow is not limited to tiny demo files. It is still intentionally local, small, and reproducible. Generated data is synthetic and should not be treated as real customer data.

Generate 1,000 rows:

```bash
python scripts/generate_sample_data.py \
  --rows 1000 \
  --output data/generated/orders_1k.csv \
  --seed 42
```

Generate 100,000 rows:

```bash
python scripts/generate_sample_data.py \
  --rows 100000 \
  --output data/generated/orders_100k.csv \
  --seed 42
```

Windows PowerShell example:

```powershell
python scripts/generate_sample_data.py `
  --rows 100000 `
  --output data/generated/orders_100k.csv `
  --seed 42
```

Run the analytics demo:

```bash
python scripts/run_analytics_demo.py \
  --input data/generated/orders_100k.csv \
  --schema data/expected/generated_order_schema.json \
  --output-dir data/output/analytics
```

Windows PowerShell:

```powershell
python scripts/run_analytics_demo.py `
  --input data/generated/orders_100k.csv `
  --schema data/expected/generated_order_schema.json `
  --output-dir data/output/analytics
```

Expected outputs:

```text
data/output/analytics/cleaned_orders.csv
data/output/analytics/cleaned_orders.parquet
data/output/analytics/customer_summary.csv
data/output/analytics/revenue_by_country.csv
data/output/analytics/orders_by_month.csv
data/output/analytics/source_system_summary.csv
data/output/analytics/analytics_queries.sql
data/output/analytics/benchmark_report.md
```

Example DuckDB query:

```sql
SELECT
  country,
  ROUND(SUM(revenue), 2) AS total_revenue,
  COUNT(*) AS order_count
FROM read_parquet('data/output/analytics/cleaned_orders.parquet')
GROUP BY country
ORDER BY total_revenue DESC
LIMIT 10;
```

See [docs/analytics.md](docs/analytics.md) for full analytics-ready export instructions.

## Optional BI-ready demo

v0.5.0 adds an optional BI-ready reporting demo. It loads cleaned and analytics-ready order outputs into a local PostgreSQL reporting database, creates lightweight reporting tables and SQL views, and provides instructions for exploring the data in Metabase.

This is not a production BI platform, data warehouse, Metabase production deployment, custom dashboard frontend, cloud deployment, or embedded analytics setup. It is a small local demo that shows how cleaned data can support lightweight reporting and dashboard preparation.

Generate 100,000 rows:

```bash
python scripts/generate_sample_data.py \
  --rows 100000 \
  --output data/generated/orders_100k.csv \
  --seed 42
```

Start PostgreSQL:

```bash
docker compose up -d postgres
```

Run the BI demo:

```bash
python scripts/run_bi_demo.py \
  --input data/generated/orders_100k.csv \
  --schema data/expected/generated_order_schema.json \
  --output-dir data/output/bi \
  --db-url postgresql+psycopg://dq_user:dq_password@localhost:5432/dq_demo
```

Windows PowerShell:

```powershell
python scripts/run_bi_demo.py `
  --input data/generated/orders_100k.csv `
  --schema data/expected/generated_order_schema.json `
  --output-dir data/output/bi `
  --db-url postgresql+psycopg://dq_user:dq_password@localhost:5432/dq_demo
```

Expected outputs:

```text
data/output/bi/bi_summary_report.md
data/output/bi/reporting_queries.sql
data/output/bi/metabase_dashboard_notes.md
```

Expected PostgreSQL reporting tables:

```text
cleaned_orders
customer_summary
revenue_by_country
orders_by_month
source_system_summary
```

Expected PostgreSQL reporting views:

```text
vw_revenue_by_country
vw_orders_by_month
vw_source_system_quality
vw_monthly_revenue_trend
```

Optional Metabase local demo:

```bash
docker compose up -d metabase
```

Open:

```text
http://localhost:3000
```

When Metabase runs through Docker Compose, connect to PostgreSQL with:

```text
Host: postgres
Port: 5432
Database: dq_demo
Username: dq_user
Password: dq_password
```

See [docs/bi.md](docs/bi.md) and [docs/metabase.md](docs/metabase.md) for full BI-ready demo instructions.

## Optional AI-ready data preparation

v0.6.0 adds an optional AI-ready data preparation demo. It does not call an LLM, generate embeddings, train a model, or build a RAG chatbot. Instead, it prepares clean, validated, documented, machine-readable data assets that can be handed off to later BI, ML, or AI workflows.

Generate 100,000 rows:

```bash
python scripts/generate_sample_data.py \
  --rows 100000 \
  --output data/generated/orders_100k.csv \
  --seed 42
```

Run the AI-ready demo:

```bash
python scripts/run_ai_ready_demo.py \
  --input data/generated/orders_100k.csv \
  --schema data/expected/generated_order_schema.json \
  --output-dir data/output/ai_ready \
  --dataset-name cleaned_orders
```

Windows PowerShell:

```powershell
python scripts/run_ai_ready_demo.py `
  --input data/generated/orders_100k.csv `
  --schema data/expected/generated_order_schema.json `
  --output-dir data/output/ai_ready `
  --dataset-name cleaned_orders
```

Expected outputs:

```text
data/output/ai_ready/schema_profile.json
data/output/ai_ready/data_dictionary.json
data/output/ai_ready/validation_summary.json
data/output/ai_ready/feature_ready_orders.csv
data/output/ai_ready/embedding_ready_text_fields.csv
data/output/ai_ready/ai_ready_manifest.json
data/output/ai_ready/ai_ready_summary_report.md
```

The manifest explicitly records:

```json
{
  "llm_api_called": false,
  "embedding_generated": false,
  "model_trained": false
}
```

See [docs/ai_ready.md](docs/ai_ready.md) for full AI-ready data preparation instructions.

## Optional real dataset benchmark

v0.7.0 adds an optional real dataset benchmark workflow. The default sample workflow remains lightweight, and real dataset processing is local and optional.

The recommended data source is UCI Online Retail. Users should manually download the dataset from the official source, place it under `data/external/`, run the preparation script, reuse the existing CLI workflow, and then generate a local benchmark report.

Raw datasets and full generated real dataset outputs are not committed. Benchmark results are local portfolio evidence only, not universal performance claims.

Prepare the normalized dataset:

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

Run the existing CLI workflow:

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

Generate benchmark evidence:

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
data/output/real_dataset/online_retail_normalized.csv
data/output/real_dataset/run/cleaned_online_retail.csv
data/output/real_dataset/run/etl_output.sqlite
data/output/real_dataset/run/quality_report.md
data/output/real_dataset/run/quality_report.json
data/output/real_dataset/benchmark_report.md
data/output/real_dataset/summary/revenue_by_country.csv
data/output/real_dataset/summary/revenue_by_month.csv
data/output/real_dataset/summary/cancellation_summary.csv
data/output/real_dataset/summary/missing_customer_summary.csv
```

See [docs/real_dataset_benchmark.md](docs/real_dataset_benchmark.md) and [docs/data_sources.md](docs/data_sources.md) for source, access, license, redistribution, and reproducibility notes.

## Screenshots

The screenshots support the README and documentation.

Recommended v0.7 screenshots:

- `screenshots/22_real_dataset_source_note.png`
- `screenshots/23_real_dataset_prepare_run.png`
- `screenshots/24_real_dataset_etl_run.png`
- `screenshots/25_real_dataset_quality_report.png`
- `screenshots/26_real_dataset_benchmark_report.png`
- `screenshots/27_real_dataset_summary_outputs.png`

See [screenshots/README.md](screenshots/README.md) for capture notes.

## Tests

Run all tests:

```bash
python -m compileall -q src/dq_etl_starter
python -m compileall -q scripts
pytest
```

Run v0.4 analytics tests:

```bash
pytest tests/test_generate_sample_data.py
pytest tests/test_analytics.py
pytest tests/test_exporters_parquet.py
```

Run v0.5 BI-ready tests:

```bash
pytest tests/test_bi.py
pytest tests/test_bi_reporting_sql.py
```

Run v0.6 AI-ready tests:

```bash
pytest tests/test_ai_ready.py
pytest tests/test_ai_ready_outputs.py
```

Run v0.7 real dataset benchmark tests:

```bash
pytest tests/test_real_dataset.py
pytest tests/test_real_dataset_benchmark.py
```

PostgreSQL integration tests should remain optional and should be skipped unless `DATABASE_URL` is available.

## Docker

Build and run the default workflow:

```bash
docker build -t data-quality-etl-starter:0.7.0 -t data-quality-etl-starter:latest .
docker run --rm data-quality-etl-starter:0.7.0
```

The default Docker run remains a simple reproducible CLI workflow.

If your local network is unstable during dependency installation, you can pass a custom pip index URL at build time if the Dockerfile supports `PIP_INDEX_URL`:

```bash
docker build \
  --build-arg PIP_INDEX_URL=https://pypi.org/simple \
  -t data-quality-etl-starter:0.7.0 \
  -t data-quality-etl-starter:latest \
  .
```

## Version roadmap

| Version | Main goal | Technical scope |
|---|---|---|
| v0.1.0 | Local CLI workflow baseline | pandas, Pydantic, SQLite, Markdown report, pytest, Docker |
| v0.2.0 | Optional PostgreSQL export | SQLAlchemy engine, PostgreSQL export, Docker Compose, integration docs |
| v0.3.0 | FastAPI validation service | FastAPI, Pydantic request/response models, upload/validate endpoint |
| v0.4.0 | Larger generated data + analytics-ready export | generated data, benchmark report, Parquet, DuckDB |
| v0.5.0 | BI-ready optional demo | PostgreSQL reporting tables, SQL views, optional Metabase local dashboard demo |
| v0.6.0 | AI-ready data preparation | data dictionary, schema profile, validation summary, feature-ready output, embedding-ready text extract |
| v0.7.0 | Real dataset and local benchmark proof | public retail dataset preparation, local benchmark report, source/license notes, screenshots |

## What this project is not

This project is intentionally not:

- a production data warehouse;
- an Airflow, dbt, Snowflake, Databricks, or PySpark project;
- a full backend application;
- a complex BI platform;
- a Metabase production deployment;
- an embedded analytics product;
- a production retail analytics platform;
- a public dataset redistribution repository;
- a benchmark leaderboard;
- a user management system;
- an LLM application;
- an LLM data cleaning tool;
- an embedding generation pipeline;
- a vector database project;
- a machine learning training pipeline;
- a prompt engineering framework;
- a RAG chatbot;
- an AI agent.

The design goal is small, runnable, testable, screenshot-ready, and easy to inspect.

## Generated data policy

Generated data, analytics outputs, BI demo outputs, AI-ready demo outputs, and real dataset benchmark outputs are intentionally local artifacts.

Do not commit:

```text
data/generated/
data/external/
data/raw/public/
data/output/analytics/
data/output/bi/
data/output/ai_ready/
data/output/real_dataset/
*.parquet
*.duckdb
metabase.db/
metabase-data/
postgres_data/
```

The repository should keep source code, tests, documentation, lightweight sample files, and screenshots.

## Related articles

- [Running a Real Retail Dataset Through a Python Data Quality Workflow](https://dev.to/bob_oner/running-a-real-retail-dataset-through-a-python-data-quality-workflow-490b)
- [Preparing AI-Ready Data Without Calling an LLM API](https://dev.to/bob_oner/preparing-ai-ready-data-without-calling-an-llm-api-5daf)
- [Build a Python Data Quality ETL Starter for Messy CSV, Excel, JSON, and API-Style Data](https://dev.to/bob_oner/build-a-python-data-quality-etl-starter-for-messy-csv-excel-json-and-api-style-data-46b)
- [From Data Quality Checks to Analytics-Ready Parquet with Python](https://dev.to/bob_oner/from-data-quality-checks-to-analytics-ready-parquet-with-python-39bd)
- [From Clean Data to BI-Ready Reporting Tables with Python, PostgreSQL, and Metabase](https://dev.to/bob_oner/from-clean-data-to-bi-ready-reporting-tables-with-python-postgresql-and-metabase-348p)

## License

MIT
