"""Pytest configuration and fixtures."""

import os
import uuid

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.security.jwt_util import JWTUtil

# Set test environment variables
os.environ["USE_MOCK_DATA"] = "true"
os.environ["ALLOW_DB_FAILURE"] = "true"


@pytest.fixture(scope="session")
def jwt_util():
    """JWT utility fixture."""
    return JWTUtil()


@pytest.fixture
def auth_headers(jwt_util):
    """Generate valid authentication headers."""
    user_id = str(uuid.uuid4())
    token = jwt_util.generate_access_token(user_id)
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }


@pytest.fixture
def test_user():
    """Test user data."""
    return {
        "id": str(uuid.uuid4()),
        "email": "test@example.com",
        "full_name": "Test User",
        "password": "TestPassword123!",
    }


@pytest.fixture
def test_institution():
    """Test institution data."""
    return {
        "id": str(uuid.uuid4()),
        "name": "Test Engineering College",
        "state_id": "s1",
        "district": "Test District",
        "city": "Test City",
        "established_year": 2010,
        "college_type": "Private",
    }


@pytest.fixture
def client():
    """FastAPI test client."""
    return TestClient(app)
