import pytest
from httpx import AsyncClient
from app.main import app


@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_create_incident():
    async with AsyncClient(app=app, base_url="http://test") as client:
        incident_data = {
            "title": "Test Incident",
            "description": "This is a test incident",
            "service": "test-service",
            "reporter": "test@example.com",
            "tags": ["test"]
        }
        response = await client.post("/api/v1/incidents", json=incident_data)
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == incident_data["title"]
        assert data["status"] == "open"
        assert "_id" in data or "id" in data
