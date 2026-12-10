# Installation Guide — Kyndryl MIVOP

## Prerequisites
- **Python**: 3.10+
- **Node.js**: 20+ (tested on v24.12.0) & npm
- **Database**: SQLite (zero-config local dev) or PostgreSQL 16 + `pgvector`

## Local Setup (Windows / Linux / macOS)

### 1. Environment Configuration
Copy `.env.example` to `.env` and set a strong `SECRET_KEY`.

### 2. Backend Setup
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe seed.py
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Setup
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```
Access the UI at `http://localhost:5173`.
