# Testing Report — Kyndryl MIVOP

## Automated Test Execution Summary

### 1. Backend Test Suite (`pytest -v`)
- **Command**: `backend\.venv\Scripts\python.exe -m pytest -v`
- **Result**: **11 passed, 0 failed** (executed after final backend edit).
- **Coverage**:
  - `test_auth_rbac_tenant.py`: Health check, invalid login rejection, RBAC 403 enforcement for L1/L2 operator, strict cross-tenant isolation (`403 Forbidden`).
  - `test_intelligence_and_calculations.py`: Batch ABEND/creep/peak detection, TF-IDF incident clustering, OLS capacity forecasting & <6-point guard, business value formula & `"Insufficient data to calculate"` guard, 5-strategy modernization, and human finding approval workflow.
  - `test_ingestion_rag_reports.py`: CSV ingestion validation/deduplication/quality scoring, grounded RAG citations, out-of-scope insufficient-evidence response, prompt-injection blocking, PDF (`%PDF`) & CSV export.

### 2. Frontend Build & Component Tests
- **Command**: `npm.cmd run build` (`tsc -b && vite build`) — **Passed** (0 TypeScript errors, bundle built).
- **Command**: `npm.cmd test` (`vitest run`) — **1 passed, 0 failed** (`src/App.test.tsx`).

### 3. Environment Note
- Docker daemon is not installed in the local Windows test environment; therefore `docker-compose.yml` and `Dockerfile`s are provided and verified syntactically, while runtime execution was verified directly via Python 3.10 + SQLite and Node v24/Vite.
