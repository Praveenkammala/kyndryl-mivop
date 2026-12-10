import io
import json
import pandas as pd
from sqlalchemy.orm import Session
from app.models.entities import DataImportJob, Incident

REQUIRED_COLUMNS = {
    "incidents": {"incident_key", "title", "severity", "subsystem"},
    "infrastructure_metrics": {"cpu_util_pct", "memory_util_pct", "dasd_util_pct"},
}


def ingest_dataset(
    db: Session,
    tenant_id: str,
    filename: str,
    dataset_type: str,
    raw_bytes: bytes,
    uploaded_by: str,
    is_simulated: bool = True,
) -> DataImportJob:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "csv"
    errors: list[str] = []
    rows: list[dict] = []

    try:
        if ext == "csv":
            df = pd.read_csv(io.BytesIO(raw_bytes))
            rows = df.where(pd.notnull(df), None).to_dict(orient="records")
        elif ext == "json":
            parsed = json.loads(raw_bytes.decode("utf-8"))
            rows = parsed if isinstance(parsed, list) else parsed.get("records", [])
        elif ext in {"txt", "log"}:
            lines = [ln.strip() for ln in raw_bytes.decode("utf-8", errors="replace").splitlines() if ln.strip()]
            rows = [
                {
                    "incident_key": f"LOG-{idx+1}",
                    "title": ln[:120],
                    "description": ln,
                    "severity": "High" if any(k in ln.upper() for k in ["ABEND", "ERROR", "S0C7", "S322"]) else "Low",
                    "subsystem": "JES2" if "JES" in ln.upper() or "ABEND" in ln.upper() else "z/OS",
                }
                for idx, ln in enumerate(lines)
            ]
        else:
            errors.append(f"Unsupported format '.{ext}' for structured dataset ingestion.")
    except Exception as exc:
        errors.append(f"File parse failure: {str(exc)}")

    total_rows = len(rows)
    valid_rows = 0
    duplicate_rows = 0
    error_rows = 0

    req_cols = REQUIRED_COLUMNS.get(dataset_type, set())
    if rows and req_cols:
        missing_cols = req_cols - set(rows[0].keys())
        if missing_cols:
            errors.append(f"Schema validation error: missing required columns {sorted(missing_cols)}")

    existing_keys = set()
    if dataset_type == "incidents" and not errors:
        existing_keys = {
            r[0] for r in db.query(Incident.incident_key).filter(Incident.tenant_id == tenant_id).all()
        }
        seen_in_file = set()
        for idx, row in enumerate(rows):
            key = str(row.get("incident_key") or "").strip()
            title = str(row.get("title") or "").strip()
            if not key or not title:
                error_rows += 1
                errors.append(f"Row {idx+1}: missing incident_key or title")
                continue
            if key in existing_keys or key in seen_in_file:
                duplicate_rows += 1
                continue
            seen_in_file.add(key)
            db.add(Incident(
                tenant_id=tenant_id,
                incident_key=key,
                title=title[:255],
                description=str(row.get("description") or title),
                category=str(row.get("category") or "Imported Operational"),
                severity=str(row.get("severity") or "Medium"),
                subsystem=str(row.get("subsystem") or "z/OS"),
                status=str(row.get("status") or "Open"),
                manual_effort_minutes=float(row.get("manual_effort_minutes") or 30.0),
                is_simulated=is_simulated,
            ))
            valid_rows += 1
    elif not errors:
        valid_rows = total_rows

    if total_rows == 0 and not errors:
        errors.append("Empty dataset: 0 records found.")
        quality_score = 0.0
    elif total_rows == 0:
        quality_score = 0.0
    else:
        quality_score = round(max(0.0, (valid_rows / total_rows) * 100.0), 1)

    job = DataImportJob(
        tenant_id=tenant_id,
        filename=filename,
        dataset_type=dataset_type,
        file_format=ext,
        total_rows=total_rows,
        valid_rows=valid_rows,
        duplicate_rows=duplicate_rows,
        error_rows=error_rows,
        quality_score=quality_score,
        lineage_json={
            "source_file": filename,
            "dataset_type": dataset_type,
            "is_simulated": is_simulated,
            "ingested_by": uploaded_by,
        },
        errors_json=errors[:20],
        uploaded_by=uploaded_by,
        is_simulated=is_simulated,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job
