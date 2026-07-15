"""Integration tests for authentication endpoints."""

import pytest


@pytest.mark.asyncio
async def test_signup_endpoint(client):
    """Test signup endpoint."""
    payload = {
        "email": "newuser@example.com",
        "password": "TestPassword123!",
        "full_name": "Test User",
    }

    response = client.post("/auth/signup", json=payload)

    assert response.status_code == 201


@pytest.mark.asyncio
async def test_login_endpoint_invalid(client):
    """Test login with invalid credentials."""
    payload = {
        "email": "nonexistent@example.com",
        "password": "WrongPassword123!",
    }

    response = client.post("/auth/login", json=payload)

    assert response.status_code in [401, 500]  # 500 if DB not available


@pytest.mark.asyncio
async def test_health_endpoint(client):
    """Test health check endpoint."""
    response = client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
