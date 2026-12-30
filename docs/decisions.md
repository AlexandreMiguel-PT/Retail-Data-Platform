# Architecture decisions

## ADR-001 — Start with SQLite and use raw staging tables

**Status:** Accepted for Phase 1.

SQLite provides immediate, portable SQL access without a database service. The raw layer retains source fields as text to preserve malformed values. Later phases will migrate the typed model and pipelines to PostgreSQL and a lakehouse.

This is a training architecture, not a recommendation to use SQLite as a production enterprise warehouse.
