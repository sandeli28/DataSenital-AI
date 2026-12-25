from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


def login():
    response = client.post("/api/v1/auth/login", json={
        "email": "admin@datasentinel.local",
        "password": "admin",
    })
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_health_and_payload_job():
    assert client.get("/api/v1/health/live").status_code == 200
    headers = login()
    response = client.post("/api/v1/jobs/payloads", headers=headers, json={
        "expected": {"records": [{"order_id": 1, "amount": 100}]},
        "actual": {"records": [{"order_id": 1, "amount": 100}]},
        "matching_keys": ["order_id"],
        "contract": {"required_checks": ["COUNT", "KEYS", "DUPLICATES", "FIELDS"]},
    })
    assert response.status_code == 202
    job_id = response.json()["job_id"]
    report = client.get(f"/api/v1/jobs/{job_id}/report", headers=headers)
    assert report.status_code == 200
    assert report.json()["integrity_status"] == "PASS"
