from datetime import datetime, timedelta, timezone
import random
from sqlalchemy.orm import Session
from app.core.security import get_password_hash
from app.models.entities import (
    Application,
    BatchJob,
    CapacityRecord,
    CostAssumption,
    DocumentChunk,
    Environment,
    ImpactMetric,
    Incident,
    InfrastructureMetric,
    JobExecution,
    KnowledgeDocument,
    OperationalActivity,
    SLARecord,
    Tenant,
    User,
)

DEMO_PASSWORD_HASH = get_password_hash("MivopDemo!2026")


def _chunk_text(text: str, chunk_size: int = 550, overlap: int = 80) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        chunks.append(text[start:end].strip())
        if end == len(text):
            break
        start = max(0, end - overlap)
    return [c for c in chunks if c]


KNOWLEDGE_DOCS_SEED = [
    (
        "zos_jes2_batch_runbook.md",
        "md",
        "JES2",
        """# IBM z/OS JES2 Batch Operations & ABEND Remediation Runbook (Simulated)
## S0C7 Data Exception
An S0C7 ABEND indicates invalid packed-decimal (COMP-3) data during arithmetic or comparison in COBOL/PL/I programs.
Root causes: uninitialized WORKING-STORAGE fields, malformed upstream VSAM/flat-file records, or missing numeric validation.
Standard L2 Action: Inspect CEEDUMP/SYSUDUMP offset, verify input dataset DCB/LRECL, quarantine malformed record, and coordinate with Application Support before restarting from checkpoint step. Never modify production JCL without Change Advisory Board approval.

## S322 Time-Out ABEND
An S322 ABEND occurs when a job or step exceeds the CPU time limit specified in JOB/EXEC TIME= parameter or JES2 job class default.
Root causes: DB2 tablespace scan due to missing RUNSTATS, infinite loop in COBOL paragraph, or unindexed VSAM KSDS sequential read.
Standard L2 Action: Review SMF Type 30 CPU consumption, check DB2 EXPLAIN plan and RUNSTATS currency, and validate batch window overlap.

## U4038 Language Environment ABEND
U4038 typically wraps an unhandled LE condition (e.g., IGZ0035S file status 35/39 or dynamic SQL error). Check SYSOUT/CEEMSG for the underlying IGZ or DSN message.""",
    ),
    (
        "db2_cics_performance_guide.md",
        "md",
        "DB2",
        """# DB2 for z/OS & CICS Transaction Performance Optimization Guide (Simulated)
## Buffer Pool & EDM Pool Tuning
Low DB2 buffer pool hit ratios (<92% for online OLTP) cause excessive synchronous DASD I/O and elevated CICS response times.
Monitor SMF Type 100/101/102 accounting records and IFCID 002 statistics.
## CICS MaxTask & SOS (Short on Storage)
When CICS regions approach MXT (Max Tasks) or experience DFHSM0131/DFHSM0133 Short-on-Storage alerts, transaction queuing spikes and SLA breaches occur.
Recommended checks: verify EDSALIM, inspect long-running conversational tasks, and review DB2 thread reuse (RCT/DB2CONN) to prevent thread contention.""",
    ),
    (
        "smf_capacity_msu_optimization.md",
        "md",
        "SMF",
        """# Mainframe Capacity Planning & 4-Hour Rolling Average (4HRA) MSU Guide (Simulated)
## Tailored Fit Pricing & 4HRA Peak Shaving
IBM Z software licensing (MLC / Tailored Fit Pricing) is heavily influenced by peak 4-hour rolling average (4HRA) MSU utilization measured via SMF Type 70 and Type 72 records.
Shifting non-critical batch workloads or ad-hoc reporting jobs out of the peak online CICS/DB2 window (typically 09:00-14:00) can reduce 4HRA peaks by 8-15% without hardware upgrades.
## DASD & VSAM Reorganization
High DASD utilization (>85%) and excessive VSAM CI/CA splits degrade batch I/O elapsed time. Schedule IDCAMS REORG during maintenance windows and enable zHyperLink/HyperPAV where supported.""",
    ),
    (
        "racf_security_compliance_ops.md",
        "md",
        "RACF",
        """# RACF Security & Operational Governance Standard (Simulated)
## Automated Password Reset & Dataset Access Requests
Repetitive L1 RACF password resets and temporary dataset access tickets consume significant manual operator effort.
Implementing self-service identity workflows with dual-control approval and automated audit logging (SMF Type 80) reduces L1 ticket volume while preserving least-privilege compliance.""",
    ),
]


def seed_all(db: Session) -> dict:
    if db.query(Tenant).count() > 0:
        return {"status": "already_seeded", "tenants": db.query(Tenant).count()}

    rng = random.Random(42)
    now = datetime.now(timezone.utc)

    # 1. Create two isolated tenants
    apex = Tenant(
        name="Apex Global Bank (Simulated)",
        slug="apex-bank",
        industry="Banking & Financial Services",
        is_simulated=True,
    )
    meridian = Tenant(
        name="Meridian Insurance Group (Simulated)",
        slug="meridian-ins",
        industry="Insurance & Healthcare",
        is_simulated=True,
    )
    db.add_all([apex, meridian])
    db.flush()

    # 2. Users across all enterprise roles
    apex_users = [
        ("admin@apex.mivop.demo", "Platform Administrator", "platform_admin"),
        ("operator@apex.mivop.demo", "Alex Rivera (L1/L2 Ops)", "l1_l2_operator"),
        ("sysprog@apex.mivop.demo", "Priya Nair (SysProg)", "system_programmer"),
        ("capacity@apex.mivop.demo", "Marcus Chen (Capacity Eng)", "capacity_engineer"),
        ("opsmanager@apex.mivop.demo", "Elena Rostova (Ops Manager)", "operations_manager"),
        ("sdm@apex.mivop.demo", "David Thorne (Service Delivery)", "service_delivery_manager"),
        ("architect@apex.mivop.demo", "Sarah Jenkins (Enterprise Arch)", "enterprise_architect"),
        ("consultant@apex.mivop.demo", "Vikram Patel (Modernization)", "modernization_consultant"),
        ("exec@apex.mivop.demo", "Claire Sterling (VP Technology)", "executive"),
    ]
    for email, name, role in apex_users:
        db.add(User(
            tenant_id=apex.id,
            email=email,
            full_name=name,
            hashed_password=DEMO_PASSWORD_HASH,
            role=role,
        ))

    db.add(User(
        tenant_id=meridian.id,
        email="ops@meridian.mivop.demo",
        full_name="Jordan Lee (Meridian Ops)",
        hashed_password=DEMO_PASSWORD_HASH,
        role="operations_manager",
    ))

    # 3. Environments
    apex_prod = Environment(
        tenant_id=apex.id, name="PROD-LPAR1", env_type="PROD",
        zos_version="z/OS 2.5", hardware_model="IBM z16", total_msu=2400.0, is_simulated=True,
    )
    apex_uat = Environment(
        tenant_id=apex.id, name="UAT-LPAR2", env_type="UAT",
        zos_version="z/OS 2.5", hardware_model="IBM z16", total_msu=600.0, is_simulated=True,
    )
    apex_dr = Environment(
        tenant_id=apex.id, name="DR-LPAR1", env_type="DR",
        zos_version="z/OS 2.4", hardware_model="IBM z15", total_msu=1800.0, is_simulated=True,
    )
    meridian_prod = Environment(
        tenant_id=meridian.id, name="MRD-PROD1", env_type="PROD",
        zos_version="z/OS 2.5", hardware_model="IBM z15", total_msu=1400.0, is_simulated=True,
    )
    db.add_all([apex_prod, apex_uat, apex_dr, meridian_prod])
    db.flush()

    # 4. Applications
    apps_data = [
        ("CORE-PAY", "Core Payment Settlement", "Tier-1", "COBOL", "DB2", "CICS", "Tight", 99.99, "High", 34.0),
        ("CARD-AUTH", "Real-Time Card Authorization", "Tier-1", "COBOL", "IMS", "CICS", "Tight", 99.99, "High", 26.0),
        ("GL-LEDGER", "Enterprise General Ledger", "Tier-2", "COBOL", "VSAM", "JES2", "Moderate", 99.90, "Medium", 18.0),
        ("RISK-BATCH", "Basel Risk & Regulatory Reporting", "Tier-2", "PL/I", "DB2", "JES2", "Moderate", 99.50, "Low", 14.0),
        ("CUST-STMT", "Customer Statement Archive", "Tier-3", "COBOL", "VSAM", "JES2", "Loose", 99.00, "Low", 8.0),
    ]
    apex_apps = []
    for code, name, crit, lang, db_t, tm, coup, avail, lat, msu_s in apps_data:
        app = Application(
            tenant_id=apex.id, environment_id=apex_prod.id,
            app_code=code, name=name, criticality=crit,
            primary_language=lang, database_tech=db_t, transaction_manager=tm,
            integration_coupling=coup, availability_req_pct=avail,
            latency_sensitivity=lat, annual_msu_share_pct=msu_s, is_simulated=True,
        )
        db.add(app)
        apex_apps.append(app)

    mrd_app = Application(
        tenant_id=meridian.id, environment_id=meridian_prod.id,
        app_code="CLM-PROC", name="Claims Adjudication Engine", criticality="Tier-1",
        primary_language="COBOL", database_tech="DB2", transaction_manager="CICS",
        integration_coupling="Moderate", availability_req_pct=99.95,
        latency_sensitivity="High", annual_msu_share_pct=45.0, is_simulated=True,
    )
    db.add(mrd_app)
    db.flush()

    # 5. Cost Assumptions
    db.add(CostAssumption(
        tenant_id=apex.id,
        labor_rate_hourly=95.0,
        msu_monthly_cost=420.0,
        dasd_tb_monthly_cost=185.0,
        downtime_hourly_cost=28000.0,
        currency="USD",
        is_simulated=True,
    ))
    db.add(CostAssumption(
        tenant_id=meridian.id,
        labor_rate_hourly=88.0,
        msu_monthly_cost=390.0,
        dasd_tb_monthly_cost=175.0,
        downtime_hourly_cost=18000.0,
        currency="USD",
        is_simulated=True,
    ))

    # 6. Batch Jobs & 210 Historical Job Executions (30 days)
    batch_defs = [
        ("PAYEOD01", "JES2", apex_apps[0], "22:00", "23:30", 3600, "Gold", ["PAYVAL00"]),
        ("PAYSTL02", "JES2", apex_apps[0], "23:30", "01:30", 4200, "Gold", ["PAYEOD01"]),
        ("CARDFRD1", "JES2", apex_apps[1], "00:00", "02:00", 3000, "Gold", []),
        ("GLPOST01", "JES2", apex_apps[2], "01:00", "03:30", 5400, "Silver", ["PAYSTL02"]),
        ("RISKVAR1", "DB2", apex_apps[3], "02:00", "05:00", 7200, "Silver", ["GLPOST01"]),
        ("STMTGEN1", "JES2", apex_apps[4], "09:30", "12:00", 4800, "Bronze", []),  # Runs during peak!
        ("DB2REORG", "DB2", apex_apps[0], "03:00", "04:30", 2400, "Gold", []),
    ]
    batch_jobs = []
    for jname, sub, app, ws, we, exp_sec, tier, deps in batch_defs:
        bj = BatchJob(
            tenant_id=apex.id, environment_id=apex_prod.id, application_id=app.id,
            job_name=jname, subsystem=sub, schedule_window_start=ws,
            schedule_window_end=we, expected_duration_sec=exp_sec,
            sla_tier=tier, dependencies_json=deps, is_simulated=True,
        )
        db.add(bj)
        batch_jobs.append(bj)
    db.flush()

    for day_offset in range(30):
        run_dt = now - timedelta(days=29 - day_offset)
        for idx, bj in enumerate(batch_jobs):
            # Inject realistic patterns:
            # - PAYSTL02 has recurring S0C7 failures (~25% of runs)
            # - RISKVAR1 has increasing duration trend + S322 timeouts
            # - GLPOST01 has occasional delays cascading from PAYSTL02
            status = "Completed"
            rc = "0000"
            abend = None
            delayed = 0.0
            dur = int(bj.expected_duration_sec * rng.uniform(0.85, 1.05))

            if bj.job_name == "PAYSTL02" and day_offset in {3, 7, 11, 15, 19, 23, 27}:
                status = "Failed"
                rc = "ABEND"
                abend = "S0C7"
                dur = int(bj.expected_duration_sec * 0.45)
                delayed = 42.0
            elif bj.job_name == "RISKVAR1":
                # Gradual 45% duration creep over 30 days due to stale RUNSTATS
                creep = 1.0 + (day_offset / 29.0) * 0.48
                dur = int(bj.expected_duration_sec * creep * rng.uniform(0.95, 1.08))
                if day_offset in {20, 25, 28}:
                    status = "Failed"
                    rc = "ABEND"
                    abend = "S322"
                    delayed = 65.0
                elif dur > bj.expected_duration_sec * 1.15:
                    status = "Delayed"
                    delayed = round((dur - bj.expected_duration_sec) / 60.0, 1)
            elif bj.job_name == "GLPOST01" and day_offset in {3, 7, 11, 15, 19, 23, 27}:
                status = "Delayed"
                delayed = 48.0
                dur = int(bj.expected_duration_sec * 1.22)
            elif bj.job_name == "CARDFRD1" and day_offset in {10, 22}:
                status = "Failed"
                rc = "U4038"
                abend = "U4038"
                delayed = 25.0

            db.add(JobExecution(
                tenant_id=apex.id,
                batch_job_id=bj.id,
                run_date=run_dt,
                duration_sec=dur,
                return_code=rc,
                abend_code=abend,
                cpu_sec=round(dur * rng.uniform(0.06, 0.14), 2),
                status=status,
                delayed_minutes=delayed,
                is_simulated=True,
            ))

    # 7. Incidents (42 realistic incidents with recurring clusters)
    incident_templates = [
        ("PAYSTL02 S0C7 Data Exception in Settlement Step", "Batch Failure", "High", "JES2", apex_apps[0], 55.0, "Open"),
        ("RISKVAR1 S322 CPU Timeout during DB2 Tablespace Scan", "Performance", "High", "DB2", apex_apps[3], 70.0, "Open"),
        ("CICS Region CICSP1 Short-on-Storage Warning DFHSM0131", "Resource Contention", "Critical", "CICS", apex_apps[1], 65.0, "Investigating"),
        ("GLPOST01 Missed Batch Completion Window (>45 min delay)", "SLA Risk", "Medium", "JES2", apex_apps[2], 35.0, "Resolved"),
        ("RACF L1 Password Reset & Temp Dataset Access Request", "Access & Identity", "Low", "RACF", apex_apps[0], 20.0, "Resolved"),
        ("VSAM KSDS CI/CA Split High I/O Wait on CUST.MASTER", "Storage I/O", "Medium", "VSAM", apex_apps[4], 45.0, "Resolved"),
    ]
    for i in range(42):
        tmpl = incident_templates[i % len(incident_templates)]
        if i % 7 == 0:
            tmpl = incident_templates[0]  # extra weight on S0C7
        elif i % 5 == 0:
            tmpl = incident_templates[4]  # extra weight on RACF repetitive manual work
        created = now - timedelta(days=rng.randint(0, 29), hours=rng.randint(0, 23))
        st = tmpl[6] if i < 12 else "Resolved"
        db.add(Incident(
            tenant_id=apex.id,
            environment_id=apex_prod.id,
            application_id=tmpl[4].id,
            incident_key=f"INC-{10400 + i}",
            title=tmpl[0],
            description=f"{tmpl[0]} observed on PROD-LPAR1 subsystem {tmpl[3]}. Automated telemetry flag triggered.",
            category=tmpl[1],
            severity=tmpl[2],
            subsystem=tmpl[3],
            status=st,
            manual_effort_minutes=tmpl[5],
            created_at=created,
            resolved_at=(created + timedelta(minutes=int(tmpl[5]))) if st == "Resolved" else None,
            is_simulated=True,
        ))

    # Meridian isolated incident
    db.add(Incident(
        tenant_id=meridian.id,
        environment_id=meridian_prod.id,
        application_id=mrd_app.id,
        incident_key="MRD-9001",
        title="Meridian Claims DB2 Deadlock on CLM_HDR",
        description="Isolated Meridian tenant incident for tenant-isolation verification.",
        category="Database",
        severity="High",
        subsystem="DB2",
        status="Open",
        manual_effort_minutes=40.0,
        created_at=now - timedelta(hours=3),
        is_simulated=True,
    ))

    # 8. Infrastructure Metrics (60 points over 30 days)
    for d in range(30):
        ts = now - timedelta(days=29 - d)
        # Peak window vs off-peak
        cpu = min(96.0, 68.0 + (d * 0.45) + rng.uniform(-4.0, 6.5))
        mem = min(92.0, 72.0 + (d * 0.25) + rng.uniform(-2.0, 3.0))
        dasd = min(94.0, 76.0 + (d * 0.35) + rng.uniform(-1.5, 2.0))
        msu_used = round(2400.0 * (cpu / 100.0), 1)
        db.add(InfrastructureMetric(
            tenant_id=apex.id, environment_id=apex_prod.id, subsystem="z/OS",
            metric_timestamp=ts, cpu_util_pct=round(cpu, 1), memory_util_pct=round(mem, 1),
            dasd_util_pct=round(dasd, 1), msu_used=msu_used, msu_capacity=2400.0,
            iops=round(4800 + d * 45 + rng.uniform(-200, 300), 0), is_simulated=True,
        ))
        # UAT environment deliberately underutilized
        db.add(InfrastructureMetric(
            tenant_id=apex.id, environment_id=apex_uat.id, subsystem="z/OS",
            metric_timestamp=ts, cpu_util_pct=round(rng.uniform(14.0, 24.0), 1),
            memory_util_pct=round(rng.uniform(22.0, 32.0), 1),
            dasd_util_pct=round(rng.uniform(35.0, 42.0), 1),
            msu_used=round(600.0 * 0.19, 1), msu_capacity=600.0,
            iops=850.0, is_simulated=True,
        ))

    # 9. Monthly Capacity Records (12 months for linear trend forecasting)
    for m in range(12):
        p_dt = now - timedelta(days=(11 - m) * 30)
        msu_peak = 1680.0 + m * 38.0 + rng.uniform(-15, 20)
        msu_avg = 1180.0 + m * 24.0 + rng.uniform(-10, 15)
        st_used = 42.0 + m * 1.45
        db.add(CapacityRecord(
            tenant_id=apex.id, environment_id=apex_prod.id, period_date=p_dt,
            msu_peak=round(msu_peak, 1), msu_avg=round(msu_avg, 1),
            storage_tb_used=round(st_used, 2), storage_tb_total=65.0,
            growth_rate_pct=round(2.1 + (m * 0.05), 2), is_simulated=True,
        ))

    # 10. SLA Records
    for app in apex_apps:
        actual = 99.96 if app.app_code == "CARD-AUTH" else (99.45 if app.app_code == "GL-LEDGER" else 99.85)
        breaches = 2 if app.app_code in {"GL-LEDGER", "RISK-BATCH"} else 0
        db.add(SLARecord(
            tenant_id=apex.id, environment_id=apex_prod.id, application_id=app.id,
            period_date=now, target_pct=app.availability_req_pct,
            actual_pct=actual, breaches_count=breaches, is_simulated=True,
        ))

    # 11. Operational Activities (for automation savings discovery)
    activities = [
        ("RACF Password & Access Provisioning", "Manual L1 ticket handling for RACF resets and dataset permits", 85, 18.0, True, apex_apps[0]),
        ("Batch ABEND Restart & Log Triage", "Manual JCL SYSOUT inspection and restart coordination for PAYSTL02/RISKVAR1", 28, 45.0, True, apex_apps[0]),
        ("SMF Monthly Capacity Excel Consolidation", "Manual extraction of SMF 70/72 CSVs for executive capacity reporting", 4, 240.0, True, apex_apps[3]),
        ("CICS Region Health Check", "Daily manual CEMT I TASK / storage check across PROD regions", 60, 15.0, True, apex_apps[1]),
    ]
    for atype, desc, freq, mins, auto, app in activities:
        db.add(OperationalActivity(
            tenant_id=apex.id, application_id=app.id, activity_type=atype,
            description=desc, frequency_per_month=freq, manual_minutes=mins,
            automatable=auto, is_simulated=True,
        ))

    # 12. Knowledge Documents for RAG
    for fname, dtype, dtag, content in KNOWLEDGE_DOCS_SEED:
        chunks = _chunk_text(content)
        kd = KnowledgeDocument(
            tenant_id=apex.id, filename=fname, doc_type=dtype, domain_tag=dtag,
            char_count=len(content), chunk_count=len(chunks),
            uploaded_by="system@apex.mivop.demo", is_simulated=True,
        )
        db.add(kd)
        db.flush()
        for idx, ch in enumerate(chunks):
            db.add(DocumentChunk(
                document_id=kd.id, tenant_id=apex.id, chunk_index=idx,
                content=ch, metadata_json={"filename": fname, "domain": dtag, "is_simulated": True},
            ))

    # 13. Business Impact Measurement Scenarios
    db.add_all([
        ImpactMetric(
            tenant_id=apex.id,
            scenario_name="Scenario 1: Batch S0C7 & S322 Root-Cause Triage",
            baseline_analysis_min=52.0,
            assisted_analysis_min=8.5,
            baseline_report_min=180.0,
            assisted_report_min=4.0,
            recurring_incidents_detected=14,
            batch_patterns_detected=3,
            recommendations_accepted=3,
            measured_hours_saved=24.5,
            estimated_cost_savings=27930.0,
            measurement_type="Controlled Test Scenario (Simulated)",
        ),
        ImpactMetric(
            tenant_id=apex.id,
            scenario_name="Scenario 2: Monthly Capacity & Executive Value Report",
            baseline_analysis_min=240.0,
            assisted_analysis_min=15.0,
            baseline_report_min=300.0,
            assisted_report_min=3.5,
            recurring_incidents_detected=8,
            batch_patterns_detected=2,
            recommendations_accepted=2,
            measured_hours_saved=18.0,
            estimated_cost_savings=20520.0,
            measurement_type="Controlled Test Scenario (Simulated)",
        ),
    ])

    db.commit()
    return {"status": "seeded", "tenants": 2, "batch_executions": 210, "incidents": 43}
