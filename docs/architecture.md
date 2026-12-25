# Architecture

DataSentinel separates the platform database from source and destination datasets. FastAPI owns authentication, contracts and job lifecycle. The synchronous local runner executes the same deterministic validation service used by the Celery worker in deployed mode. LangGraph-style state routing collects scoped evidence and verifies evidence links before saving reports.

Groq is optional. Clean jobs never call the provider. Failed jobs preserve deterministic findings and can enter a rule-based or unavailable investigation state.
