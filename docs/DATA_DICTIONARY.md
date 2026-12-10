# Data Dictionary — Kyndryl MIVOP

| Entity | Key Fields | Description |
|---|---|---|
| `Tenant` | `id`, `name`, `slug`, `industry`, `is_simulated` | Isolated customer organization |
| `Environment` | `name`, `env_type`, `zos_version`, `hardware_model`, `total_msu` | Mainframe LPAR (PROD, UAT, DR) |
| `Application` | `app_code`, `criticality`, `primary_language`, `database_tech`, `transaction_manager` | Business workload metadata |
| `BatchJob` | `job_name`, `subsystem`, `schedule_window_start/end`, `expected_duration_sec`, `sla_tier` | Scheduled JES2/DB2 job definition |
| `JobExecution` | `run_date`, `duration_sec`, `return_code`, `abend_code`, `status`, `delayed_minutes` | Historical job run telemetry |
| `Incident` | `incident_key`, `title`, `category`, `severity`, `subsystem`, `manual_effort_minutes` | ITSM incident record |
| `InfrastructureMetric` | `cpu_util_pct`, `memory_util_pct`, `dasd_util_pct`, `msu_used`, `iops` | Time-series LPAR performance |
| `CapacityRecord` | `period_date`, `msu_peak`, `msu_avg`, `storage_tb_used`, `storage_tb_total` | Monthly capacity planning record |
| `CostAssumption` | `labor_rate_hourly`, `msu_monthly_cost`, `dasd_tb_monthly_cost`, `currency` | Customer unit cost inputs |
| `Finding` | `module`, `title`, `evidence_json`, `confidence_score`, `fact_type`, `review_status` | 10-part operational finding |
| `BusinessValueEstimate` | `manual_hours_saved_monthly`, `annual_labor_savings`, `annual_infra_savings`, `insufficient_data` | Quantified business value |
