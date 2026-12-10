# Deployment Guide — Kyndryl MIVOP

## Containerized Deployment (Docker & Docker Compose)
1. Copy `.env.example` to `.env` and configure:
   - `SECRET_KEY` (64+ char random hex)
   - `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`
   - `AI_PROVIDER` (`demo`, `openai`, or `ollama`) and `OPENAI_API_KEY` if applicable
2. Launch the stack:
   ```bash
   docker compose up -d --build
   ```
3. Services exposed:
   - Frontend (Nginx + React): `http://localhost:8080`
   - Backend (FastAPI): `http://localhost:8000` (health check at `/health`)
   - PostgreSQL (`pgvector/pgvector:pg16`): port `5432`

## Backup & Recovery
- **PostgreSQL**: Schedule `pg_dump -Fc -U mivop mivop > mivop_backup_$(date +%F).dump` daily.
- **Restore**: `pg_restore -U mivop -d mivop --clean mivop_backup.dump`.

## Pre-Production Enterprise Readiness Checklist
Docker Compose proves local container orchestration only; **it does not constitute enterprise production readiness**. Before production adoption, complete:
1. Enterprise SSO / OIDC (e.g., Entra ID / Okta) integration replacing local demo passwords.
2. TLS termination (HTTPS) at load balancer / ingress with managed certificates.
3. Secrets vault integration (HashiCorp Vault, AWS Secrets Manager, or Azure Key Vault).
4. SOC 2 / ISO 27001 / GDPR compliance review and penetration testing.
5. High-availability PostgreSQL cluster with automated failover and encrypted backups.
