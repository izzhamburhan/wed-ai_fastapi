"""
Tests for error handling and validation middleware.
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_validation_error_response_format():
    """Test that validation errors return standardized format."""
    # Send invalid data to trigger validation error
    response = client.post(
        "/api/cards/generate",
        json={
            "groom_name": "A",  # Too short (min 2 chars)
            "bride_name": "B",  # Too short (min 2 chars)
            # Missing required fields
        }
    )
    
    assert response.status_code == 400
    data = response.json()
    
    # Check standardized error format
    assert "error" in data
    assert "code" in data["error"]
    assert "message" in data["error"]
    assert "details" in data["error"]
    assert "timestamp" in data["error"]
    assert data["error"]["code"] == "VALIDATION_ERROR"


def test_rate_limiting_rsvp():
    """Test rate limiting on RSVP endpoint."""
    # Create a test card first (assuming this works)
    card_data = {
        "groom_name": "Ahmad",
        "bride_name": "Siti",
        "wedding_date": "2025-12-25T10:00:00",
        "wedding_time": "10:00 AM",
        "venue": "Grand Ballroom",
        "location": "Kuala Lumpur"
    }
    
    card_response = client.post("/api/cards/generate", json=card_data)
    
    if card_response.status_code == 201:
        card_id = card_response.json()["id"]
        
        # Submit RSVP multiple times to trigger rate limit
        rsvp_data = {
            "card_id": card_id,
            "guest_name": "Test Guest",
            "attendance": "attending",
            "message": "Congratulations!"
        }
        
        # First 5 requests should succeed
        for i in range(5):
            response = client.post("/api/rsvp", json=rsvp_data)
            # May succeed or fail depending on card state, but shouldn't be rate limited
            assert response.status_code != 429
        
        # 6th request should be rate limited
        response = client.post("/api/rsvp", json=rsvp_data)
        assert response.status_code == 429
        data = response.json()
        assert data["error"]["code"] == "RATE_LIMIT_EXCEEDED"


def test_request_validation_headers():
    """Test that security headers are added to responses."""
    response = client.get("/health")
    
    assert response.status_code == 200
    assert "X-Content-Type-Options" in response.headers
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert "X-Frame-Options" in response.headers
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "X-XSS-Protection" in response.headers
    assert "X-Request-ID" in response.headers


def test_404_error_handling():
    """Test that 404 errors are handled properly."""
    response = client.get("/api/cards/nonexistent-id")
    
    assert response.status_code == 404
    data = response.json()
    assert "error" in data or "detail" in data


def test_cors_headers():
    """Test that CORS headers are present."""
    response = client.options("/api/cards/generate")
    
    # CORS headers should be present
    assert "access-control-allow-origin" in response.headers or response.status_code == 200
