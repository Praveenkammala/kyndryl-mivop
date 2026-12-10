# Database Schema — Kyndryl MIVOP

MIVOP uses a normalized relational schema defined in `backend/app/models/entities.py` and managed via SQLAlchemy 2.0 and Alembic (`backend/alembic/`). Every operational and analytical table carries a `tenant_id` foreign key for strict tenant isolation.

## Entity Relationship Overview

```mermaid
erDiagram
    TENANTS ||--o{ USERS : has
    TENANTS ||--o{ ENVIRONMENTS : owns
    TENANTS ||--o{ APPLICATIONS : owns
    TENANTS ||--o{ INCIDENTS : logs
    TENANTS ||--o{ BATCH_JOBS : schedules
    BATCH_JOBS ||--o{ JOB_EXECUTIONS : records
    ENVIRONMENTS ||--o{ INFRASTRUCTURE_METRICS : emits
    ENVIRONMENTS ||--o{ CAPACITY_RECORDS : summarizes
    TENANTS ||--o{ FINDINGS : generates
    FINDINGS ||--o{ RECOMMENDATIONS : produces
    FINDINGS ||--o{ BUSINESS_VALUE_ESTIMATES : quantifies
    APPLICATIONS ||--o{ MODERNIZATION_ASSESSMENTS : evaluates
    KNOWLEDGE_DOCUMENTS ||--o{ DOCUMENT_CHUNKS : splits
```

## Core Tables (22 Entities)
- **Identity & Tenancy**: `tenants`, `users`, `audit_events`
- **Mainframe Topology**: `environments`, `applications`, `cost_assumptions`
- **Operational Telemetry**: `incidents`, `batch_jobs`, `job_executions`, `infrastructure_metrics`, `capacity_records`, `sla_records`, `operational_activities`
- **Intelligence & Value**: `analysis_runs`, `findings`, `recommendations`, `business_value_estimates`, `modernization_assessments`, `impact_metrics`
- **Knowledge & Ingestion**: `knowledge_documents`, `document_chunks`, `data_import_jobs`
