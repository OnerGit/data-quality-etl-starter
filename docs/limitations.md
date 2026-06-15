# Limitations

This repository is intentionally small and practical. It is designed to demonstrate a repeatable local data quality workflow, not to become an enterprise data platform.

## General limitations

This project is not:

- a production data warehouse;
- a production retail analytics platform;
- a benchmark leaderboard;
- a public dataset redistribution repository;
- an Airflow, dbt, Snowflake, Databricks, or PySpark project;
- a full backend application;
- a custom frontend application;
- a cloud deployment template;
- an authentication or authorization system;
- a machine learning training pipeline;
- an LLM application;
- a RAG chatbot;
- an AI agent.

## v0.7 real dataset benchmark limitations

The v0.7 real dataset workflow is optional and local-only.

It shows that a public retail/e-commerce-style dataset can be mapped into a project-friendly schema, passed through the existing validation and cleaning workflow, and summarized for local benchmark evidence.

It does not claim:

- universal runtime performance;
- production-scale retail analytics coverage;
- complete business intelligence modeling;
- official dataset quality certification;
- automatic dataset download or redistribution.

## Data handling limitations

The repository should not contain:

- raw public datasets downloaded manually;
- full normalized real dataset outputs;
- full cleaned real dataset outputs;
- local SQLite databases generated from real datasets;
- private customer data;
- client data;
- API credentials;
- tokens or secrets.

Use `data/external/` and `data/output/real_dataset/` only as local working directories.
