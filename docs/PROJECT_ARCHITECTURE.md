# Project Architecture — Kyndryl MIVOP

## 1. Architectural Pattern
MIVOP is built as a **Modular Monolith** to maximize development velocity, transactional consistency, and operational simplicity while maintaining clean service boundaries for future horizontal scaling.

## 2. System Architecture Diagram

```mermaid
flowchart TB
    User["Enterprise User (8 RBAC Roles)"] --> UI["React + TypeScript + Vite + Tailwind + Recharts"]
    UI -->|HTTPS / JWT Bearer| API["FastAPI REST API (/api/v1)"]
    API --> Auth["JWT Auth + RBAC + Rate Limiter + Tenant Guard"]
    Auth --> Services

    subgraph Services["Core Intelligence & Analytics Services"]
        Ingest["Data Ingestion & Quality"]
        Batch["Batch Workload Analyzer"]
        Inc["Incident Correlator (TF-IDF)"]
        Cap["Capacity & OLS Forecaster"]
        Val["Business Value Engine"]
        Mod["Modernization Engine"]
        Prio["Prioritization Engine"]
        RAG["RAG & Prompt-Injection Guard"]
        Rep["PDF / CSV Report Generator"]
    end

    Services --> DB[("PostgreSQL + pgvector / SQLite Dev")]
    Services --> AI["LLM Provider Abstraction (Demo / OpenAI / Ollama)"]
```

## 3. Intelligence Workflow

```mermaid
flowchart LR
    Data["CSV / JSON / Log / PDF / MD"] --> Val["Schema & Quality Validation"]
    Val --> DB[("Tenant-Isolated Store")]
    DB --> Det["Deterministic & Statistical Engines"]
    Det --> Findings["10-Part Findings + Confidence + Fact Type"]
    Findings --> Human["Human Review (Approve / Reject)"]
    Human --> Value["Business Value & Prioritization"]
    Value --> Report["Executive PDF / CSV Report"]
```
