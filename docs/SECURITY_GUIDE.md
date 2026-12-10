# Security Guide — Kyndryl MIVOP

## Implemented Controls
1. **Authentication**: JWT Bearer tokens (`HS256`) with configurable expiration (`ACCESS_TOKEN_EXPIRE_MINUTES`) and `bcrypt` password hashing via `passlib`.
2. **Role-Based Access Control (RBAC)**: 9 enterprise roles (`l1_l2_operator`, `system_programmer`, `capacity_engineer`, `operations_manager`, `service_delivery_manager`, `enterprise_architect`, `modernization_consultant`, `executive`, `platform_admin`) enforced at every API route via `require_permission(...)`.
3. **Strict Tenant Isolation**: `resolve_tenant_id()` enforces that non-admin users can only query or mutate records belonging to their authenticated `tenant_id`; cross-tenant requests return `403 Forbidden`.
4. **Rate Limiting**: `slowapi` enforces per-IP limits (`30/minute` on `/auth/login`, `120/minute` default).
5. **Secure File Uploads**: Enforces `MAX_UPLOAD_SIZE_MB` (25 MB) and strict file extension allowlists.
6. **RAG Prompt-Injection Protection**: `sanitize_untrusted_text()` strips known prompt-injection directives from uploaded documents, and `query_knowledge_base()` blocks injection patterns in user queries.
7. **Audit Logging**: Immutable `audit_events` table logs logins, analysis runs, finding reviews, uploads, and cost-assumption updates without logging passwords or secrets.
8. **No Autonomous Production Changes**: MIVOP is strictly advisory; all recommendations require human review and CAB approval.
