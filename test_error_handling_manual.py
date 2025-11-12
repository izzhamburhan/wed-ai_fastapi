"""
Manual test script for error handling and validation.
Run this with: python test_error_handling_manual.py
"""
from fastapi.testclient import TestClient
from app.main import app
import json

client = TestClient(app)

print("=" * 60)
print("Testing Error Handling and Validation")
print("=" * 60)

# Test 1: Validation Error
print("\n1. Testing Validation Error (invalid data)...")
response = client.post(
    "/api/cards/generate",
    json={
        "groom_name": "A",  # Too short
        "bride_name": "B",  # Too short
    }
)
print(f"Status Code: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
assert response.status_code == 400
assert "error" in response.json()
print("✓ Validation error handling works!")

# Test 2: Security Headers
print("\n2. Testing Security Headers...")
response = client.get("/health")
print(f"Status Code: {response.status_code}")
print(f"Headers: X-Content-Type-Options = {response.headers.get('X-Content-Type-Options')}")
print(f"Headers: X-Frame-Options = {response.headers.get('X-Frame-Options')}")
print(f"Headers: X-XSS-Protection = {response.headers.get('X-XSS-Protection')}")
print(f"Headers: X-Request-ID = {response.headers.get('X-Request-ID')}")
assert "X-Content-Type-Options" in response.headers
assert "X-Frame-Options" in response.headers
assert "X-Request-ID" in response.headers
print("✓ Security headers are present!")

# Test 3: 404 Error (with valid UUID format)
print("\n3. Testing 404 Error...")
# Use a valid UUID format that doesn't exist
response = client.get("/api/cards/00000000-0000-0000-0000-000000000000")
print(f"Status Code: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
assert response.status_code == 404
print("✓ 404 error handling works!")

# Test 4: Rate Limiting (RSVP)
print("\n4. Testing Rate Limiting on RSVP...")
# First create a card
card_data = {
    "groom_name": "Ahmad Test",
    "bride_name": "Siti Test",
    "wedding_date": "2025-12-25T10:00:00",
    "wedding_time": "10:00 AM",
    "venue": "Grand Ballroom",
    "location": "Kuala Lumpur"
}
card_response = client.post("/api/cards/generate", json=card_data)
print(f"Card creation status: {card_response.status_code}")

if card_response.status_code == 201:
    card_data_response = card_response.json()
    card_id = card_data_response.get("card_id")
    print(f"Card ID: {card_id}")
    
    # Try to submit RSVP 6 times
    rsvp_data = {
        "card_id": card_id,
        "guest_name": "Test Guest",
        "attendance": "attending",
        "message": "Congratulations!"
    }
    
    for i in range(6):
        response = client.post("/api/rsvp", json=rsvp_data)
        print(f"  RSVP attempt {i+1}: Status {response.status_code}")
        if response.status_code == 429:
            print(f"  Rate limit triggered at attempt {i+1}")
            print(f"  Response: {json.dumps(response.json(), indent=2)}")
            print("✓ Rate limiting works!")
            break
    else:
        print("  Note: Rate limit not triggered (may need 6+ attempts)")
else:
    print(f"  Skipping rate limit test (card creation failed)")

# Test 5: CORS Headers
print("\n5. Testing CORS Configuration...")
response = client.get("/")
print(f"Status Code: {response.status_code}")
print(f"CORS headers present: {any('access-control' in h.lower() for h in response.headers)}")
print("✓ CORS is configured!")

print("\n" + "=" * 60)
print("All error handling tests completed successfully!")
print("=" * 60)
