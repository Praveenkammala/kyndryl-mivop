from typing import Optional
import numpy as np
from sqlalchemy.orm import Session
from app.models.entities import CapacityRecord, Environment, InfrastructureMetric


def analyze_capacity(db: Session, tenant_id: str, environment_id: Optional[str] = None) -> dict:
    envs = db.query(Environment).filter(Environment.tenant_id == tenant_id).all()
    env_map = {e.id: e for e in envs}

    mq = db.query(InfrastructureMetric).filter(InfrastructureMetric.tenant_id == tenant_id)
    if environment_id:
        mq = mq.filter(InfrastructureMetric.environment_id == environment_id)
    metrics = mq.order_by(InfrastructureMetric.metric_timestamp.asc()).all()

    cq = db.query(CapacityRecord).filter(CapacityRecord.tenant_id == tenant_id)
    if environment_id:
        cq = cq.filter(CapacityRecord.environment_id == environment_id)
    cap_records = cq.order_by(CapacityRecord.period_date.asc()).all()

    env_summaries = []
    findings = []

    for env in envs:
        if environment_id and env.id != environment_id:
            continue
        em = [m for m in metrics if m.environment_id == env.id]
        if not em:
            continue
        avg_cpu = float(np.mean([m.cpu_util_pct for m in em]))
        peak_cpu = float(np.max([m.cpu_util_pct for m in em]))
        avg_mem = float(np.mean([m.memory_util_pct for m in em]))
        avg_dasd = float(np.mean([m.dasd_util_pct for m in em]))
        peak_msu = float(np.max([m.msu_used for m in em]))

        status = "Healthy"
        if peak_cpu >= 88.0 or avg_dasd >= 84.0:
            status = "Capacity Risk"
        elif avg_cpu <= 25.0 and env.env_type != "DR":
            status = "Underutilized"

        env_summaries.append({
            "environment_id": env.id,
            "name": env.name,
            "env_type": env.env_type,
            "hardware_model": env.hardware_model,
            "total_msu": env.total_msu,
            "avg_cpu_pct": round(avg_cpu, 1),
            "peak_cpu_pct": round(peak_cpu, 1),
            "avg_memory_pct": round(avg_mem, 1),
            "avg_dasd_pct": round(avg_dasd, 1),
            "peak_msu_used": round(peak_msu, 1),
            "status": status,
        })

        if status == "Capacity Risk":
            findings.append({
                "module": "capacity",
                "title": f"High Peak CPU ({round(peak_cpu,1)}%) & DASD Pressure on {env.name}",
                "description": f"{env.name} ({env.hardware_model}) reached {round(peak_cpu,1)}% peak CPU and {round(avg_dasd,1)}% average DASD utilization.",
                "evidence": [
                    f"Peak CPU: {round(peak_cpu,1)}% ({round(peak_msu,1)} / {env.total_msu} MSU)",
                    f"Average DASD utilization: {round(avg_dasd,1)}%",
                ],
                "affected_system": env.name,
                "probable_root_cause": "Sustained workload growth and unoptimized batch/DB2 I/O during peak windows.",
                "operational_impact": "Risk of CPU queueing and CICS/batch SLA degradation during peak hours.",
                "business_impact": "Potential unplanned hardware/MSU upgrade cost if peak growth is not mitigated.",
                "confidence_score": 0.88,
                "confidence_level": "High",
                "recommended_action": "Perform 4HRA peak-shaving on non-critical batch and reclaim fragmented DASD/VSAM space.",
                "required_human_validation": "Capacity Planning Lead must validate SMF 70/72 peak intervals.",
                "fact_type": "Verified Fact",
                "manual_hours_saved_monthly": 4.0,
                "msu_saved_monthly": 45.0,
            })
        elif status == "Underutilized":
            findings.append({
                "module": "capacity",
                "title": f"Underutilized LPAR {env.name} (Avg CPU {round(avg_cpu,1)}%)",
                "description": f"Non-production LPAR {env.name} averages {round(avg_cpu,1)}% CPU across {len(em)} intervals against {env.total_msu} MSU allocation.",
                "evidence": [
                    f"Average CPU: {round(avg_cpu,1)}%, Average Memory: {round(avg_mem,1)}%",
                    f"Allocated MSU: {env.total_msu}",
                ],
                "affected_system": env.name,
                "probable_root_cause": "Static LPAR weight/capping configured for historical peak testing.",
                "operational_impact": "Trapped MSU capacity unavailable to PROD LPARs during peak.",
                "business_impact": "Inefficient software/hardware utilization.",
                "confidence_score": 0.85,
                "confidence_level": "High",
                "recommended_action": "Evaluate PR/SM dynamic weight tuning or defined capacity capping for non-prod LPAR.",
                "required_human_validation": "System Programmer must verify UAT test schedule windows before adjusting LPAR weights.",
                "fact_type": "Analytical Inference",
                "manual_hours_saved_monthly": 2.0,
                "msu_saved_monthly": 25.0,
            })

    # Statistical forecasting ONLY when >= 6 historical monthly records exist
    forecast = {
        "forecast_available": False,
        "reason": "Insufficient historical capacity records (minimum 6 monthly points required).",
        "points": [],
        "months_to_90pct_threshold": None,
    }
    if len(cap_records) >= 6:
        y = np.array([c.msu_peak for c in cap_records], dtype=float)
        x = np.arange(len(y), dtype=float)
        slope, intercept = np.polyfit(x, y, 1)
        prod_cap = max([e.total_msu for e in envs if e.env_type == "PROD"] or [2400.0])
        threshold = prod_cap * 0.90
        months_to_thresh = None
        if slope > 0 and y[-1] < threshold:
            months_to_thresh = int(np.ceil((threshold - y[-1]) / slope))

        pts = []
        for idx, rec in enumerate(cap_records):
            pts.append({
                "label": rec.period_date.strftime("%Y-%m"),
                "actual_msu_peak": round(rec.msu_peak, 1),
                "actual_msu_avg": round(rec.msu_avg, 1),
                "forecast_msu_peak": None,
                "storage_tb_used": rec.storage_tb_used,
            })
        for f_step in range(1, 4):
            pred = float(intercept + slope * (len(y) - 1 + f_step))
            pts.append({
                "label": f"+{f_step}M (Forecast)",
                "actual_msu_peak": None,
                "actual_msu_avg": None,
                "forecast_msu_peak": round(pred, 1),
                "storage_tb_used": None,
            })
        forecast = {
            "forecast_available": True,
            "method": "Ordinary Least Squares Linear Trend (NumPy)",
            "monthly_msu_growth": round(float(slope), 2),
            "months_to_90pct_threshold": months_to_thresh,
            "points": pts,
        }

    timeseries = [
        {
            "timestamp": m.metric_timestamp.strftime("%Y-%m-%d"),
            "environment": env_map[m.environment_id].name if m.environment_id in env_map else "LPAR",
            "cpu_util_pct": m.cpu_util_pct,
            "memory_util_pct": m.memory_util_pct,
            "dasd_util_pct": m.dasd_util_pct,
            "msu_used": m.msu_used,
        }
        for m in metrics[-60:]
    ]

    return {
        "environments": env_summaries,
        "timeseries": timeseries,
        "forecast": forecast,
        "findings": findings,
    }
