"""test_admin.py — Test P4 admin endpoints: /api/v1/admin/notices and /api/v1/admin/reindex."""

import os
import sys

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_admin_notices_without_secret():
    """Creating a notice without admin secret should return unavailable."""
    resp = client.post("/api/v1/admin/notices", json={"title": "Test", "date": "2024-01-01", "category": "notices"})
    data = resp.json()
    assert data["status"] == "unavailable"
    assert data["detail"] == "admin secret required"


def test_admin_notices_with_valid_secret():
    """Creating a notice with valid admin secret should succeed (or fail gracefully)."""
    # Read ADMIN_SECRET from .env
    env_path = os.path.join(os.path.dirname(__file__), "..", "..", "backend", ".env")
    admin_secret = ""
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            for line in f:
                if line.startswith("ADMIN_SECRET="):
                    admin_secret = line.strip().split("=", 1)[1].strip('"').strip("'")

    resp = client.post(
        "/api/v1/admin/notices",
        json={"title": "Test Notice", "link": "https://example.com", "date": "2024-01-01", "category": "notices"},
        headers={"X-Admin-Secret": admin_secret or "test-secret"},
    )
    data = resp.json()
    # May return ok or error depending on Supabase availability, but should not crash
    assert resp.status_code == 200
    # Should have status field
    assert "status" in data


def test_admin_notices_missing_title():
    """Creating a notice without title should return validation error."""
    env_path = os.path.join(os.path.dirname(__file__), "..", "..", "backend", ".env")
    admin_secret = ""
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            for line in f:
                if line.startswith("ADMIN_SECRET="):
                    admin_secret = line.strip().split("=", 1)[1].strip('"').strip("'")

    resp = client.post(
        "/api/v1/admin/notices",
        json={"link": "https://example.com", "date": "2024-01-01", "category": "notices"},
        headers={"X-Admin-Secret": admin_secret or "test-secret"},
    )
    data = resp.json()
    assert data["status"] == "error"
    assert "title is required" in data["detail"]


def test_admin_notices_missing_category():
    """Creating a notice without category should return validation error."""
    env_path = os.path.join(os.path.dirname(__file__), "..", "..", "backend", ".env")
    admin_secret = ""
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            for line in f:
                if line.startswith("ADMIN_SECRET="):
                    admin_secret = line.strip().split("=", 1)[1].strip('"').strip("'")

    resp = client.post(
        "/api/v1/admin/notices",
        json={"title": "Test Notice", "link": "https://example.com", "date": "2024-01-01", "category": ""},
        headers={"X-Admin-Secret": admin_secret or "test-secret"},
    )
    data = resp.json()
    assert data["status"] == "error"
    assert "category is required" in data["detail"]


def test_admin_notices_invalid_category():
    """Creating a notice with invalid category should return validation error."""
    env_path = os.path.join(os.path.dirname(__file__), "..", "..", "backend", ".env")
    admin_secret = ""
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            for line in f:
                if line.startswith("ADMIN_SECRET="):
                    admin_secret = line.strip().split("=", 1)[1].strip('"').strip("'")

    resp = client.post(
        "/api/v1/admin/notices",
        json={"title": "Test Notice", "link": "https://example.com", "date": "2024-01-01", "category": "invalid_cat"},
        headers={"X-Admin-Secret": admin_secret or "test-secret"},
    )
    data = resp.json()
    assert data["status"] == "error"
    assert "must be one of" in data["detail"]


def test_admin_reindex_without_secret():
    """Reindexing without admin secret should return unavailable."""
    resp = client.post("/api/v1/admin/reindex", headers={"X-Admin-Secret": "wrong-secret"})
    data = resp.json()
    assert data["status"] == "unavailable"
    assert data["detail"] == "admin secret required"


def test_admin_reindex_with_valid_secret_no_pipeline():
    """Reindexing with valid secret but no embedding pipeline should return not_configured."""
    env_path = os.path.join(os.path.dirname(__file__), "..", "..", "backend", ".env")
    admin_secret = ""
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            for line in f:
                if line.startswith("ADMIN_SECRET="):
                    admin_secret = line.strip().split("=", 1)[1].strip('"').strip("'")

    resp = client.post(
        "/api/v1/admin/reindex",
        headers={"X-Admin-Secret": admin_secret or "test-secret"},
    )
    data = resp.json()
    # Should report not_configured since embedding pipeline is not available
    assert resp.status_code == 200
    assert data["status"] == "not_configured"
    assert "embedding pipeline not available" in data["detail"]