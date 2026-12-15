import pytest
from fastapi.testclient import TestClient

from app.database import init_db
from app.main import app

@pytest.fixture
def client(tmp_path, monkeypatch):
    db_file =tmp_path / "test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
    monkeypatch.setenv("API_KEY", "test-secret-key")
    init_db()
    with TestClient(app) as test_client:
        yield test_client
        
def test_security_headers_present(client):
    response = client.get("/health")
    assert response.headers.get("X-Content-Type-Options") == "nosniff"
    assert response.headers.get("X-Frame-Options") == "DENY"
    
def test_incidents_require_api_key(client):
    response_chave_errada = client.get("/incidents", headers={"X-API-Key": "chave-errada"})
    response_sem_header = client.get("/incidents")
    
    assert response_chave_errada.status_code == 401
    assert response_sem_header.status_code == 401

def test_create_list_and_delete_incident(client):
    response_valid_incident = client.post("/incidents",headers={"X-API-Key": "test-secret-key"}, json={
        "title": "Test Incident",
        "description": "This is a test incident.",
        "severity": "critical"
    })
    
    assert response_valid_incident.status_code == 201
    incident_id = response_valid_incident.json()["id"]
    
    response_list = client.get("/incidents", headers={"X-API-Key": "test-secret-key"})
    
    assert response_list.status_code == 200 and len(response_list.json()) == 1
    
    response_delete = client.delete(f"/incidents/{incident_id}", headers={"X-API-Key": "test-secret-key"})
    
    assert response_delete.status_code == 204
    
    response_try_delete_again = client.delete(f"/incidents/{incident_id}", headers={"X-API-Key": "test-secret-key"})
    
    assert response_try_delete_again.status_code == 404
    
def test_rejects_extra_fields_and_invalid_limit(client):
    response_extra_fields = client.post("/incidents", headers={"X-API-Key": "test-secret-key"}, json={
        "title": "Extra Fields Incident",
        "description": "This incident has extra fields.",
        "severity": "high",
        "is_admin": "True"
    })
    
    assert response_extra_fields.status_code == 422
    
    response_invalid_limit = client.get("/incidents?limit=999", headers={"X-API-Key": "test-secret-key"})
    
    assert response_invalid_limit.status_code == 422
    
def test_sql_injection_payload_is_treated_as_plain_text(client):
    response_sql_injection = client.post("/incidents", headers={"X-API-Key": "test-secret-key"}, json={
        "title": "'; DROP TABLE incidents; --",
        "description": "Attempting SQL injection.",
        "severity": "critical"
    })
    
    assert response_sql_injection.status_code == 201
    
    response_list_sql_injection = client.get("/incidents", headers={"X-API-Key": "test-secret-key"})
    
    assert response_list_sql_injection.status_code == 200
    
    assert response_list_sql_injection.json()[0]["title"] == "'; DROP TABLE incidents; --"
    