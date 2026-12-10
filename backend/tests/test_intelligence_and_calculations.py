from tests.conftest import login_as


def test_batch_and_incident_intelligence(client):
    admin = login_as(client, "admin@apex.mivop.demo")
    headers = {"Authorization": f"Bearer {admin['access_token']}"}

    batch = client.get("/api/v1/batch/analysis", headers=headers).json()
    job_names = {j["job_name"]: j for j in batch["jobs"]}
    assert "PAYSTL02" in job_names
    assert "Recurring Failures" in job_names["PAYSTL02"]["flags"]
    assert "Increasing Duration" in job_names["RISKVAR1"]["flags"]
    assert "Peak 4HRA Overlap" in job_names["STMTGEN1"]["flags"]

    inc = client.get("/api/v1/incidents/analysis", headers=headers).json()
    assert len(inc["clusters"]) >= 2


def test_capacity_forecasting_and_insufficient_data_guard(client):
    # Apex has 12 monthly records -> forecast available
    admin = login_as(client, "admin@apex.mivop.demo")
    headers = {"Authorization": f"Bearer {admin['access_token']}"}
    cap = client.get("/api/v1/capacity/analysis", headers=headers).json()
    assert cap["forecast"]["forecast_available"] is True
    assert len(cap["forecast"]["points"]) == 15

    # Meridian has 0 capacity records -> must NOT fabricate forecast
    mrd = login_as(client, "ops@meridian.mivop.demo")
    mrd_headers = {"Authorization": f"Bearer {mrd['access_token']}"}
    mrd_cap = client.get("/api/v1/capacity/analysis", headers=mrd_headers).json()
    assert mrd_cap["forecast"]["forecast_available"] is False


def test_business_value_formula_and_missing_cost_guard(client):
    sdm = login_as(client, "sdm@apex.mivop.demo")
    headers = {"Authorization": f"Bearer {sdm['access_token']}"}

    # With seeded labor rate ($95/hr), values calculate transparently
    val = client.get("/api/v1/value/opportunities", headers=headers).json()
    assert val["summary"]["total_annual_value"] > 0
    assert val["summary"]["insufficient_data_count"] == 0

    # Remove labor_rate_hourly -> must display "Insufficient data to calculate"
    upd = client.put(
        "/api/v1/value/assumptions",
        headers=headers,
        json={"labor_rate_hourly": None, "msu_monthly_cost": 420.0, "currency": "USD"},
    )
    assert upd.status_code == 200
    opps = upd.json()["opportunities"]
    assert any(o["display_value"] == "Insufficient data to calculate" for o in opps)

    # Restore labor rate
    client.put(
        "/api/v1/value/assumptions",
        headers=headers,
        json={"labor_rate_hourly": 95.0, "msu_monthly_cost": 420.0, "currency": "USD"},
    )


def test_modernization_and_human_review(client):
    admin = login_as(client, "admin@apex.mivop.demo")
    headers = {"Authorization": f"Bearer {admin['access_token']}"}

    mod = client.get("/api/v1/modernization/assessments", headers=headers).json()
    strategies = {m["app_code"]: m["strategy"] for m in mod["items"]}
    assert strategies["CORE-PAY"] == "Retain and optimize on IBM Z"
    assert strategies["CUST-STMT"] == "Consider selective workload migration"

    findings = client.get("/api/v1/intelligence/findings", headers=headers).json()["items"]
    assert len(findings) >= 4
    fid = findings[0]["id"]
    rev = client.post(f"/api/v1/intelligence/findings/{fid}/review", headers=headers, json={"decision": "Approved"})
    assert rev.status_code == 200
    assert rev.json()["review_status"] == "Approved"
