from datetime import datetime, timedelta, timezone
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.deps import require_permission, resolve_tenant_id
from app.core.database import get_db
from app.models.entities import (
    Application,
    BatchJob,
    BusinessValueEstimate,
    Environment,
    Finding,
    Incident,
    InfrastructureMetric,
    JobExecution,
    ModernizationAssessment,
    SLARecord,
    Tenant,
    User,
)

router = APIRouter(prefix="/dashboard", tags=["Module A: Enterprise Intelligence Dashboard"])


@router.get("/overview")
def get_dashboard_overview(
    tenant_id: Optional[str] = Query(None),
    environment_id: Optional[str] = Query(None),
    subsystem: Optional[str] = Query(None),
    application_id: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(require_permission("read:dashboard")),
    db: Session = Depends(get_db),
):
    tid = resolve_tenant_id(current_user, tenant_id)
    tenant = db.query(Tenant).filter(Tenant.id == tid).first()
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    inc_q = db.query(Incident).filter(Incident.tenant_id == tid, Incident.created_at >= cutoff)
    if environment_id:
        inc_q = inc_q.filter(Incident.environment_id == environment_id)
    if subsystem:
        inc_q = inc_q.filter(Incident.subsystem == subsystem)
    if application_id:
        inc_q = inc_q.filter(Incident.application_id == application_id)
    if severity:
        inc_q = inc_q.filter(Incident.severity == severity)
    incidents = inc_q.all()

    job_q = db.query(BatchJob).filter(BatchJob.tenant_id == tid)
    if environment_id:
        job_q = job_q.filter(BatchJob.environment_id == environment_id)
    if subsystem:
        job_q = job_q.filter(BatchJob.subsystem == subsystem)
    if application_id:
        job_q = job_q.filter(BatchJob.application_id == application_id)
    jobs = job_q.all()
    job_ids = [j.id for j in jobs]

    execs = []
    if job_ids:
        execs = (
            db.query(JobExecution)
            .filter(JobExecution.tenant_id == tid, JobExecution.batch_job_id.in_(job_ids), JobExecution.run_date >= cutoff)
            .all()
        )
    failed_execs = sum(1 for e in execs if e.status == "Failed")
    batch_success_pct = round(((len(execs) - failed_execs) / len(execs)) * 100.0, 1) if execs else 100.0

    sla_q = db.query(SLARecord).filter(SLARecord.tenant_id == tid)
    if application_id:
        sla_q = sla_q.filter(SLARecord.application_id == application_id)
    slas = sla_q.all()
    avg_sla = round(sum(s.actual_pct for s in slas) / len(slas), 2) if slas else None

    metric_q = db.query(InfrastructureMetric).filter(InfrastructureMetric.tenant_id == tid)
    if environment_id:
        metric_q = metric_q.filter(InfrastructureMetric.environment_id == environment_id)
    metrics = metric_q.order_by(InfrastructureMetric.metric_timestamp.asc()).all()
    avg_cpu = round(sum(m.cpu_util_pct for m in metrics) / len(metrics), 1) if metrics else 0.0
    avg_dasd = round(sum(m.dasd_util_pct for m in metrics) / len(metrics), 1) if metrics else 0.0

    findings = db.query(Finding).filter(Finding.tenant_id == tid).all()
    values = db.query(BusinessValueEstimate).filter(BusinessValueEstimate.tenant_id == tid).all()
    mods = db.query(ModernizationAssessment).filter(ModernizationAssessment.tenant_id == tid).all()

    total_annual_val = sum(v.total_annual_value or 0.0 for v in values if not v.insufficient_data)
    total_hours_mo = sum(v.manual_hours_saved_monthly for v in values)

    # Compute Operational Health Score (0-100) from actual DB telemetry
    open_crit = sum(1 for i in incidents if i.status != "Resolved" and i.severity in {"Critical", "High"})
    health_score = max(35.0, min(99.0, round(
        (batch_success_pct * 0.45) + ((avg_sla or 99.0) * 0.35) + (max(0, 20 - open_crit * 1.5)),
        1,
    )))

    # Incident trend by day
    trend_map: dict[str, int] = {}
    for inc in incidents:
        d_key = inc.created_at.strftime("%m-%d")
        trend_map[d_key] = trend_map.get(d_key, 0) + 1
    incident_trend = [{"date": k, "count": v} for k, v in sorted(trend_map.items())[-14:]]

    envs = db.query(Environment).filter(Environment.tenant_id == tid).all()
    apps = db.query(Application).filter(Application.tenant_id == tid).all()

    return {
        "tenant": {"id": tid, "name": tenant.name if tenant else "Unknown", "is_simulated": tenant.is_simulated if tenant else True},
        "filters": {
            "environments": [{"id": e.id, "name": e.name, "env_type": e.env_type} for e in envs],
            "applications": [{"id": a.id, "app_code": a.app_code, "name": a.name} for a in apps],
            "subsystems": ["JES2", "DB2", "CICS", "IMS", "RACF", "VSAM"],
            "severities": ["Critical", "High", "Medium", "Low"],
        },
        "kpis": {
            "operational_health_score": health_score,
            "total_incidents": len(incidents),
            "open_incidents": sum(1 for i in incidents if i.status != "Resolved"),
            "batch_success_rate_pct": batch_success_pct,
            "batch_failures": failed_execs,
            "sla_compliance_pct": avg_sla,
            "avg_cpu_util_pct": avg_cpu,
            "avg_dasd_util_pct": avg_dasd,
            "active_findings": len(findings),
            "automation_opportunities": len([v for v in values if v.manual_hours_saved_monthly > 0]),
            "modernization_candidates": len(mods),
            "potential_annual_value": round(total_annual_val, 2),
            "recoverable_hours_monthly": round(total_hours_mo, 1),
        },
        "charts": {
            "incident_trend": incident_trend,
            "resource_utilization": [
                {
                    "date": m.metric_timestamp.strftime("%m-%d"),
                    "cpu": m.cpu_util_pct,
                    "memory": m.memory_util_pct,
                    "dasd": m.dasd_util_pct,
                }
                for m in metrics[-20:]
            ],
        },
        "is_simulated": tenant.is_simulated if tenant else True,
    }
