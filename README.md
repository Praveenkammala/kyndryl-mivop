# Kyndryl Mainframe Intelligence & Value Optimization Platform (MIVOP)

An enterprise-grade, multi-tenant AI & deterministic analytics platform that transforms IBM Mainframe operational telemetry (SMF, JES2, CICS, DB2, IMS, VSAM, RACF, incident tickets, and batch history) into **evidence-backed operational findings, transparent financial business-value opportunities, and objective modernization strategies**.

> **Important Notice**: All preloaded datasets (`Apex Global Bank (Simulated)` and `Meridian Insurance Group (Simulated)`) are **synthetic simulated datasets**. MIVOP complements existing monitoring/ITSM tools and does not claim unauthorized integration with Kyndryl Bridge or any internal Kyndryl product.

## Key Capabilities (Modules A–J)
- **Module A — Enterprise Intelligence Dashboard**: Multi-dimensional filters (Customer, Environment, Time Period, Subsystem, Application, Severity) with live database-computed KPIs and charts.
- **Module B — AI-Powered Operational Intelligence**: Cross-source correlation generating 10-part structured findings distinguishing *Verified Facts*, *Analytical Inferences*, and *AI Hypotheses*, with mandatory human review.
- **Module C — Mainframe Batch Workload Intelligence**: Detects recurring ABENDs (`S0C7`, `S322`, `U4038`), elapsed duration creep, missed windows, and 4HRA peak overlap (read-only advisory; never modifies production JCL).
- **Module D — Intelligent Incident & Problem Management**: TF-IDF cosine similarity clustering to group recurring incidents and link Mainframe runbooks.
- **Module E — Infrastructure & Capacity Intelligence**: LPAR CPU/Memory/DASD telemetry and OLS linear trend MSU forecasting (guarded against insufficient historical data).
- **Module F — Mainframe Business Value Discovery Engine**: Transparent formulas converting hours and MSU savings into annual value; displays `"Insufficient data to calculate"` when unit cost inputs are missing.
- **Module G — Mainframe Modernization Intelligence**: Objective 5-strategy evaluation (*Retain & optimize on IBM Z*, *Modernize on IBM Z*, *Integrate with cloud services*, *Selective migration*, *Further assessment*).
- **Module H — AI Knowledge & Research Assistant (RAG)**: Grounded retrieval over PDF/TXT/MD/DOCX/CSV runbooks with citations and prompt-injection protection.
- **Module I — Customer Value Report Generator**: One-click PDF & CSV exports clearly separating simulated vs. actual data.
- **Module J — Opportunity Prioritization Engine**: Weighted multi-criteria scoring (`Critical`, `High`, `Medium`, `Low`) with scenario simulation.

## Quick Start (Local Development)
### 1. Backend
```powershell
cd backend
.\.venv\Scripts\python.exe seed.py
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```
### 2. Frontend
```powershell
cd frontend
npm.cmd run dev
```
Open `http://localhost:5173` and use the **Quick Role Selector** (password: `MivopDemo!2026`).

## Documentation Index
- [Project Architecture](docs/PROJECT_ARCHITECTURE.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [API Documentation](docs/API_DOCUMENTATION.md)
- [Installation Guide](docs/INSTALLATION_GUIDE.md)
- [Deployment Guide](docs/DEPLOYMENT_GUIDE.md)
- [Security Guide](docs/SECURITY_GUIDE.md)
- [AI Model Documentation](docs/AI_MODEL_DOCUMENTATION.md)
- [Data Dictionary](docs/DATA_DICTIONARY.md)
- [Testing Report](docs/TESTING_REPORT.md)
- [User Guide](docs/USER_GUIDE.md)
- [Business Value Methodology](docs/BUSINESS_VALUE_METHODOLOGY.md)
- [Limitations & Assumptions](docs/LIMITATIONS_AND_ASSUMPTIONS.md)
- [5-Minute Campaign Presentation](docs/PRESENTATION_5MIN.md)
