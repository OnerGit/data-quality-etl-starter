# Data sources

This project keeps source code, tests, lightweight sample files, documentation, and screenshots in the repository. Larger public datasets and generated real dataset outputs are local-only artifacts.

## UCI Online Retail

The default v0.7.0 real dataset benchmark uses the UCI Online Retail dataset.

- Source name: UCI Online Retail
- Source page: <https://archive.ics.uci.edu/dataset/352/online%2Bretail>
- Citation: Chen, D. (2015). Online Retail [Dataset]. UCI Machine Learning Repository. <https://doi.org/10.24432/C5BW33>
- License note: Creative Commons Attribution 4.0 International (CC BY 4.0)
- Access method: manual download from the official UCI Machine Learning Repository page
- Expected local filename in this project: `data/external/online_retail.xlsx`

The dataset is a transactional retail/e-commerce-style dataset. It is useful for validating a workflow that maps external columns into a normalized schema, detects common data quality issues, and produces repeatable local reporting outputs.

## Local-only raw data policy

This repository does not redistribute the full raw dataset. Users should obtain the dataset from the official source and place it under `data/external/` for local validation.

Recommended local path:

```text
data/external/online_retail.xlsx
```

The following paths are intentionally ignored by Git:

```text
data/external/
data/raw/public/
data/output/real_dataset/
```

Do not commit:

- the raw UCI xlsx/csv file;
- full normalized real dataset outputs;
- full cleaned real dataset outputs;
- local SQLite databases created from the real dataset;
- generated Parquet files from the real dataset;
- private, client, or sensitive data.

## Redistribution policy

Even when a dataset license allows sharing or adaptation with attribution, this project keeps the full dataset out of the repository to keep the project lightweight and to avoid turning the repository into a dataset mirror.

The repository should contain:

- scripts that can prepare the dataset locally;
- schema mapping examples;
- tests using small fixtures;
- documentation and screenshots;
- benchmark report examples only when they contain summary metrics and do not redistribute full raw or cleaned records.

## Future dataset note

The Olist Brazilian E-Commerce Public Dataset may be a good future multi-table case study. It is intentionally not the default v0.7.0 workflow because v0.7.0 is focused on a single-table retail transaction benchmark that stays small, easy to explain, and easy to reproduce locally.

## No private or client data policy

Do not place private customer data, client exports, API credentials, tokens, secrets, or sensitive business files in this repository.

For client work, use this repository as a template or demonstration asset, then run client-specific data processing in a separate private environment with appropriate data handling controls.
