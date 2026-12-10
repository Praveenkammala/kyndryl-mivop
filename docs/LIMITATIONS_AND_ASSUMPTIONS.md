# Limitations and Assumptions — Kyndryl MIVOP

1. **Simulated Datasets**: All preloaded telemetry (`Apex Global Bank (Simulated)`, `Meridian Insurance Group (Simulated)`) is synthetic and clearly labelled `is_simulated=True`.
2. **No Unauthorized Internal Integrations**: MIVOP does not claim integration with Kyndryl Bridge, ServiceNow, or IBM Z OMEGAMON unless explicitly configured via sanctioned APIs.
3. **Advisory Only**: MIVOP never modifies production JCL, JES2 schedules, DB2 catalogs, or LPAR weights autonomously. All actions require human validation and Change Advisory Board (CAB) approval.
4. **Statistical Forecasting Guard**: Capacity forecasting requires at least 6 historical monthly records; otherwise, no forecast is generated.
5. **AI Demo Mode**: When no external LLM key (`OPENAI_API_KEY` or `OLLAMA`) is configured, MIVOP runs in deterministic & statistical Demo Mode without fabricating LLM responses.
6. **Enterprise Production Readiness**: Before enterprise deployment, SSO/OIDC, TLS, enterprise secrets management, and compliance sign-off are required.
