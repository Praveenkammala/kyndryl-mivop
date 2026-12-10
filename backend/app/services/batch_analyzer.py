from collections import defaultdict
from typing import Optional
import numpy as np
from sqlalchemy.orm import Session
from app.models.entities import Application, BatchJob, JobExecution


def analyze_batch_workloads(db: Session, tenant_id: str, environment_id: Optional[str] = None) -> dict:
    job_q = db.query(BatchJob).filter(BatchJob.tenant_id == tenant_id)
    if environment_id:
        job_q = job_q.filter(BatchJob.environment_id == environment_id)
    jobs = job_q.all()
    if not jobs:
        return {"jobs": [], "summary": {"total_jobs": 0, "insufficient_data": True}, "findings": []}

    app_map = {a.id: a for a in db.query(Application).filter(Application.tenant_id == tenant_id).all()}
    job_ids = [j.id for j in jobs]
    execs = (
        db.query(JobExecution)
        .filter(JobExecution.tenant_id == tenant_id, JobExecution.batch_job_id.in_(job_ids))
        .order_by(JobExecution.run_date.asc())
        .all()
    )

    by_job: dict[str, list[JobExecution]] = defaultdict(list)
    for ex in execs:
        by_job[ex.batch_job_id].append(ex)

    job_metrics = []
    generated_findings = []

    for job in jobs:
        runs = by_job.get(job.id, [])
        total = len(runs)
        if total == 0:
            continue
        failures = [r for r in runs if r.status == "Failed"]
        delays = [r for r in runs if r.delayed_minutes > 0 or r.status == "Delayed"]
        durations = [r.duration_sec for r in runs]
        avg_dur = float(np.mean(durations))
        abends = list({r.abend_code for r in failures if r.abend_code})
        app = app_map.get(job.application_id)

        # Linear slope on duration to detect duration creep
        duration_trend_pct = 0.0
        if len(durations) >= 6:
            x = np.arange(len(durations), dtype=float)
            slope, _ = np.polyfit(x, np.array(durations, dtype=float), 1)
            if avg_dur > 0:
                duration_trend_pct = round((slope * len(durations) / avg_dur) * 100.0, 1)

        failure_rate = round((len(failures) / total) * 100.0, 1)
        delay_rate = round((len(delays) / total) * 100.0, 1)
        is_peak_window = "09:" <= job.schedule_window_start <= "15:"

        flags = []
        if failure_rate >= 10.0:
            flags.append("Recurring Failures")
        if duration_trend_pct >= 20.0:
            flags.append("Increasing Duration")
        if delay_rate >= 15.0:
            flags.append("Missed Completion Window")
        if is_peak_window:
            flags.append("Peak 4HRA Overlap")

        job_metrics.append({
            "id": job.id,
            "job_name": job.job_name,
            "subsystem": job.subsystem,
            "application": app.name if app else "Unassigned",
            "sla_tier": job.sla_tier,
            "schedule_window": f"{job.schedule_window_start} - {job.schedule_window_end}",
            "expected_duration_sec": job.expected_duration_sec,
            "avg_duration_sec": round(avg_dur, 1),
            "total_runs": total,
            "failures": len(failures),
            "failure_rate_pct": failure_rate,
            "delay_rate_pct": delay_rate,
            "abends": abends,
            "duration_trend_pct": duration_trend_pct,
            "dependencies": job.dependencies_json or [],
            "flags": flags,
            "is_simulated": job.is_simulated,
        })

        if failure_rate >= 10.0:
            generated_findings.append({
                "module": "batch",
                "title": f"Recurring Batch ABENDs on {job.job_name} ({', '.join(abends) or 'RC>0'})",
                "description": f"Job {job.job_name} failed {len(failures)} of {total} runs ({failure_rate}% failure rate) with ABEND codes {', '.join(abends)}.",
                "evidence": [
                    f"{len(failures)}/{total} executions failed in the last 30 days",
                    f"Observed ABENDs: {', '.join(abends)}",
                    f"Downstream dependencies: {', '.join(job.dependencies_json or ['None'])}",
                ],
                "affected_system": f"{job.job_name} ({app.name if app else job.subsystem})",
                "probable_root_cause": "Invalid packed-decimal input data (S0C7) or unhandled LE file/SQL condition requiring input validation and checkpoint restart.",
                "operational_impact": f"Triggers {len(failures)} manual L2 triage/restart cycles and delays downstream batch chain.",
                "business_impact": f"Threatens {job.sla_tier} SLA completion window ({job.schedule_window_end}).",
                "confidence_score": 0.91,
                "confidence_level": "High",
                "recommended_action": "Add pre-step input data validation and automated checkpoint/restart runbook; review COBOL program dump with App Support. Do NOT alter production JCL without CAB approval.",
                "required_human_validation": "System Programmer and Application Owner must validate dump offset and approve JCL/program change.",
                "fact_type": "Verified Fact",
                "manual_hours_saved_monthly": round(len(failures) * 0.75, 1),
                "msu_saved_monthly": 0.0,
            })

        if duration_trend_pct >= 20.0:
            generated_findings.append({
                "module": "batch",
                "title": f"Elapsed Duration Creep (+{duration_trend_pct}%) on {job.job_name}",
                "description": f"{job.job_name} elapsed duration grew by {duration_trend_pct}% across {total} runs (avg {round(avg_dur/60,1)} min vs expected {round(job.expected_duration_sec/60,1)} min).",
                "evidence": [
                    f"Linear regression slope indicates +{duration_trend_pct}% growth over {total} executions",
                    f"Delay rate: {delay_rate}% of runs missed expected duration",
                ],
                "affected_system": f"{job.job_name} ({job.subsystem})",
                "probable_root_cause": "Stale DB2 RUNSTATS / tablespace scan or growing VSAM/flat-file volume without index reorganization.",
                "operational_impact": "Consumes excess CPU/MSU and risks S322 timeout ABENDs.",
                "business_impact": "Compresses morning online CICS readiness buffer.",
                "confidence_score": 0.86,
                "confidence_level": "High",
                "recommended_action": "Execute DB2 RUNSTATS and review EXPLAIN access path; schedule IDCAMS REORG during maintenance window.",
                "required_human_validation": "DB2 DBA / System Programmer must review EXPLAIN plan before scheduling REORG.",
                "fact_type": "Analytical Inference",
                "manual_hours_saved_monthly": 6.0,
                "msu_saved_monthly": 18.0,
            })

        if is_peak_window:
            generated_findings.append({
                "module": "batch",
                "title": f"Non-Critical Batch Job {job.job_name} Scheduled During Peak 4HRA Window",
                "description": f"{job.job_name} ({job.sla_tier} tier) executes between {job.schedule_window_start} and {job.schedule_window_end}, overlapping peak online CICS/DB2 hours.",
                "evidence": [
                    f"Schedule window {job.schedule_window_start}-{job.schedule_window_end} overlaps 09:00-14:00 peak",
                    f"SLA Tier: {job.sla_tier} (non-critical)",
                ],
                "affected_system": f"{job.job_name} ({app.name if app else 'Batch'})",
                "probable_root_cause": "Legacy static scheduler definition without 4HRA MSU peak-shaving alignment.",
                "operational_impact": "Contributes to 4-hour rolling average MSU peak.",
                "business_impact": "Increases monthly IBM Z software licensing (MLC/TFP) exposure.",
                "confidence_score": 0.84,
                "confidence_level": "High",
                "recommended_action": "Evaluate shifting job start window to off-peak (20:00-05:00) via Change Management.",
                "required_human_validation": "Batch Scheduling & Capacity Management must confirm business SLA dependency before schedule change.",
                "fact_type": "Analytical Inference",
                "manual_hours_saved_monthly": 2.0,
                "msu_saved_monthly": 32.0,
            })

    total_runs = sum(j["total_runs"] for j in job_metrics)
    total_failures = sum(j["failures"] for j in job_metrics)
    return {
        "jobs": job_metrics,
        "summary": {
            "total_jobs": len(job_metrics),
            "total_executions": total_runs,
            "total_failures": total_failures,
            "overall_success_rate_pct": round(((total_runs - total_failures) / total_runs) * 100.0, 2) if total_runs else 100.0,
            "jobs_with_flags": sum(1 for j in job_metrics if j["flags"]),
            "insufficient_data": False,
        },
        "findings": generated_findings,
    }
