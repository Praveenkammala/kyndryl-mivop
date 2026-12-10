from tests.conftest import login_as


def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"


def test_login_invalid_credentials(client):
    res = client.post("/api/v1/auth/login", json={"email": "admin@apex.mivop.demo", "password": "wrong"})
    assert res.status_code == 401


def test_rbac_enforcement_for_l1_operator(client):
    session = login_as(client, "operator@apex.mivop.demo")
    headers = {"Authorization": f"Bearer {session['access_token']}"}

    # Allowed: read dashboard & batch
    assert client.get("/api/v1/dashboard/overview", headers=headers).status_code == 200
    assert client.get("/api/v1/batch/analysis", headers=headers).status_code == 200

    # Forbidden: run intelligence analysis or export executive reports
    assert client.post("/api/v1/intelligence/analyze", headers=headers).status_code == 403
    assert client.get("/api/v1/reports/export/pdf", headers=headers).status_code == 403


def test_strict_tenant_isolation(client):
    apex_admin = login_as(client, "admin@apex.mivop.demo")
    meridian_ops = login_as(client, "ops@meridian.mivop.demo")

    apex_tid = apex_admin["tenant_id"]
    meridian_headers = {"Authorization": f"Bearer {meridian_ops['access_token']}"}

    # Meridian user attempting to read Apex Bank data must be blocked (403)
    res = client.get(f"/api/v1/dashboard/overview?tenant_id={apex_tid}", headers=meridian_headers)
    assert res.status_code == 403
    assert "tenant isolation" in res.json()["detail"].lower()

    # Meridian user reading own tenant sees only Meridian incidents (MRD-9001)
    own = client.get("/api/v1/incidents/analysis", headers=meridian_headers)
    assert own.status_code == 200
    keys = [i["incident_key"] for i in own.json()["incidents"]]
    assert "MRD-9001" in keys
    assert not any(k.startswith("INC-") for k in keys)
