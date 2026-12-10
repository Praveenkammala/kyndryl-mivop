# API Documentation — Kyndryl MIVOP

Base URL: `/api/v1` (Interactive OpenAPI/Swagger available at `/docs` and ReDoc at `/redoc`).
All endpoints except `/health`, `/api/v1/auth/login`, and `/api/v1/auth/roles` require `Authorization: Bearer <JWT>`.

| Endpoint | Method | Permission | Description |
|---|---|---|---|
| `/health` | GET | Public | Service health & active AI provider |
| `/api/v1/auth/login` | POST | Public | Authenticate user & issue JWT |
| `/api/v1/auth/me` | GET | Authenticated | Current user profile & permissions |
| `/api/v1/dashboard/overview` | GET | `read:dashboard` | Module A KPIs, filters & chart series |
| `/api/v1/intelligence/analyze` | POST | `run:analysis` | Trigger cross-source analysis run |
| `/api/v1/intelligence/findings` | GET | `read:dashboard` | List 10-part findings |
| `/api/v1/intelligence/findings/{id}/review` | POST | `review:findings` | Human Approve / Reject finding |
| `/api/v1/batch/analysis` | GET | `read:batch` | Module C batch job & ABEND analysis |
| `/api/v1/incidents/analysis` | GET | `read:incidents` | Module D incident clustering & runbooks |
| `/api/v1/capacity/analysis` | GET | `read:capacity` | Module E LPAR metrics & OLS MSU forecast |
| `/api/v1/value/opportunities` | GET | `read:value` | Module F transparent value calculations |
| `/api/v1/value/assumptions` | GET/PUT | `read:value` / `write:value_assumptions` | View/update labor & MSU unit costs |
| `/api/v1/value/prioritization` | GET | `read:value` | Module J weighted priority ranking |
| `/api/v1/modernization/assessments` | GET | `read:modernization` | Module G 5-strategy app evaluation |
| `/api/v1/knowledge/documents` | GET/POST | `read:knowledge` / `query:knowledge` | Upload/list RAG documents |
| `/api/v1/knowledge/query` | POST | `query:knowledge` | Grounded RAG query with citations |
| `/api/v1/reports/preview` | GET | `read:reports` | Module I JSON report preview |
| `/api/v1/reports/export/pdf` | GET | `export:reports` | Download PDF Customer Value Report |
| `/api/v1/reports/export/csv` | GET | `export:reports` | Download CSV Customer Value Report |
| `/api/v1/ingestion/upload` | POST | `write:data` | Ingest CSV/JSON/TXT/Log with validation |
| `/api/v1/impact/summary` | GET | `read:dashboard` | Baseline vs. assisted impact metrics |
| `/api/v1/admin/tenants` | GET | Authenticated | List accessible tenants |
| `/api/v1/admin/audit-events` | GET | `read:dashboard` | Tenant audit log |
| `/api/v1/admin/ai-config` | GET | Authenticated | Active AI provider & Demo Mode status |
