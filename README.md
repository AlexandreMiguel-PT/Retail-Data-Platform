# Retail Data Platform

An end-to-end data engineering portfolio project built around a **fictional Portuguese supermarket chain**. The project evolves from SQL-based data profiling to a scalable, governed retail data platform.

**Status:** Phase 1 — raw data and problem definition. No cleaning solutions are included yet.

## Business scenario

A supermarket chain operates 150 stores across Portugal. Point-of-sale systems, supplier records, customer loyalty systems and warehouse stock feeds are not always consistent. The data team must establish trusted data, reconcile revenue and build reliable analytical infrastructure.

## Quick start

Requirements: Python 3.10+ and a SQL client (SQLite is included with Python). No cloud services or paid dependencies are necessary.

```bash
python3 src/generate_data.py
```

Open `data/retail_dirty.sqlite` in a SQLite client, such as the VS Code SQLite extension or DB Browser for SQLite. Alternatively, if the SQLite CLI is installed:

```bash
sqlite3 data/retail_dirty.sqlite
.tables
SELECT * FROM raw_sales LIMIT 10;
```

For a smaller development dataset, use `python3 src/generate_data.py --sales-lines 10000 --output data/retail_sample.sqlite`. To regenerate an existing file explicitly use `--overwrite`. The default seed makes runs with the same parameters reproducible.

The generated full database is excluded from Git to keep the repository lightweight. Generate it locally at any time.

Optional CSV export for future PostgreSQL ingestion:

```bash
python3 src/generate_data.py --output data/retail_export.sqlite --csv-dir data/csv
```

## Dataset

| Source | Business scale |
|---|---:|
| Stores | 150 |
| Suppliers | 200 |
| Products | 5,000 |
| Customers | 50,000 |
| POS line events | 1,000,000 before ingestion anomalies |
| Data history | 2025-01-01 to 2026-12-29 |
| Additional feeds | Stock snapshots, store operating calendar, ingestion logs, POS daily totals |

Raw row counts can differ from business counts because some records are duplicated or missing. All records are synthetic; emails use the reserved example.invalid domain. Nothing originates from Jerónimo Martins or any actual retailer.

Read the [data dictionary](docs/data_dictionary.md), then start with the [Phase 1 challenge brief](docs/phase_01.md). **Avoid inspecting the generator while working on the exercises** if you want to discover the issues independently.

## Roadmap

- [ ] 01 — SQL profiling, quality assessment and cleansing
- [ ] 02 — Retail analytics and reconciliation
- [ ] 03 — Relational warehouse and dimensional modelling
- [ ] 04 — Automated batch ETL/ELT
- [ ] 05 — BI dashboards
- [ ] 06 — Pipeline orchestration and monitoring
- [ ] 07 — Data governance and quality tests
- [ ] 08 — Distributed processing and lakehouse
- [ ] 09 — Real-time ingestion and CDC
- [ ] 10 — Forecasting and anomaly detection
- [ ] 11 — Cloud infrastructure and DataOps
- [ ] 12 — Enterprise architecture and operational readiness

## Working agreement

Preserve the raw source tables. Store profiling, transformations and quality checks in versioned SQL files; document findings and business assumptions with evidence. Every phase should produce a reproducible result and a clear commit history.

## Repository structure

- `src/`: reproducible synthetic dataset generator
- `data/`: locally generated source datasets (not committed)
- `sql/`: SQL investigations and transformations
- `docs/`: data dictionary, challenges and project decisions
- `tests/`: automated smoke tests
