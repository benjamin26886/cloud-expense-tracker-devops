"""
Automated test suite for the Cloud Expense Tracker REST API.

Note: Using an isolated SQLite database for tests via FastAPI dependency overrides
so CI pipelines (like GitHub Actions) can run tests quickly without needing
a live Postgres or Redis container running.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

# Using in-memory SQLite with StaticPool so all threads in TestClient share the same test DB state
SQLALCHEMY_TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_and_teardown_db():
    """Create fresh database tables before each test function and drop them afterwards."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


client = TestClient(app)


def test_health_check_endpoint():
    """Verify /health returns 200 OK and reports connected database status."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["database"] == "connected"
    assert "redis" in data


def test_create_and_get_expense():
    """Test creating an expense item via POST and fetching it back by ID."""
    payload = {
        "title": "AWS Route53 Hosted Zone",
        "amount": 0.50,
        "category": "Cloud Infrastructure",
        "description": "Monthly DNS hosting fee for portfolio domain",
    }
    create_resp = client.post("/api/v1/expenses", json=payload)
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["id"] == 1
    assert created["title"] == payload["title"]
    assert created["amount"] == 0.50
    assert created["category"] == "Cloud Infrastructure"

    # Fetch single expense by ID
    get_resp = client.get(f"/api/v1/expenses/{created['id']}")
    assert get_resp.status_code == 200
    assert get_resp.json()["title"] == "AWS Route53 Hosted Zone"


def test_list_expenses_and_category_filter():
    """Test listing expenses and filtering by category query parameter."""
    client.post(
        "/api/v1/expenses",
        json={"title": "EC2 Spot Instance", "amount": 12.0, "category": "Cloud"},
    )
    client.post(
        "/api/v1/expenses",
        json={"title": "Morning Espresso", "amount": 3.5, "category": "Food"},
    )

    all_resp = client.get("/api/v1/expenses")
    assert all_resp.status_code == 200
    assert len(all_resp.json()) == 2

    cloud_resp = client.get("/api/v1/expenses?category=Cloud")
    assert cloud_resp.status_code == 200
    cloud_items = cloud_resp.json()
    assert len(cloud_items) == 1
    assert cloud_items[0]["title"] == "EC2 Spot Instance"


def test_expense_summary_stats():
    """Verify summary endpoint accurately calculates total count, amount, and category breakdown."""
    client.post(
        "/api/v1/expenses",
        json={"title": "RDS db.t3.micro", "amount": 15.25, "category": "Cloud"},
    )
    client.post(
        "/api/v1/expenses",
        json={"title": "S3 Glacier Backup", "amount": 4.75, "category": "Cloud"},
    )
    client.post(
        "/api/v1/expenses",
        json={"title": "Udemy Terraform Course", "amount": 19.99, "category": "Education"},
    )

    summary_resp = client.get("/api/v1/expenses/summary/stats")
    assert summary_resp.status_code == 200
    summary = summary_resp.json()
    assert summary["total_count"] == 3
    assert summary["total_amount"] == 39.99
    assert summary["by_category"]["Cloud"] == 20.00
    assert summary["by_category"]["Education"] == 19.99


def test_delete_expense():
    """Test deleting an existing expense and verifying subsequent GET returns 404."""
    create_resp = client.post(
        "/api/v1/expenses",
        json={"title": "Temp Test Server", "amount": 5.0, "category": "Testing"},
    )
    expense_id = create_resp.json()["id"]

    del_resp = client.delete(f"/api/v1/expenses/{expense_id}")
    assert del_resp.status_code == 204

    get_after_del = client.get(f"/api/v1/expenses/{expense_id}")
    assert get_after_del.status_code == 404
