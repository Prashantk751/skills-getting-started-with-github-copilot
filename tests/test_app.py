import pytest
from fastapi.testclient import TestClient
from src.app import app, activities


client = TestClient(app)


def reset_data():
    """Helper function to reset activities with a single sample activity."""
    activities.clear()
    activities["Chess Club"] = {
        "description": "Learn strategies and compete in chess tournaments",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 12,
        "participants": []
    }


def setup_function():
    """Fixture that resets data before each test."""
    reset_data()


def test_get_activities():
    """Test GET /activities returns 200 and contains Chess Club."""
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert "Chess Club" in data


def test_signup_success():
    """Test successful signup to an activity."""
    response = client.post("/activities/Chess Club/signup?email=newstudent@example.com")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "signing up" in data["message"].lower() or "signed up" in data["message"].lower()
    # Verify the student was added
    assert "newstudent@example.com" in activities["Chess Club"]["participants"]


def test_signup_duplicate():
    """Test signup fails when email is already registered."""
    email = "duplicate@example.com"
    # First signup should succeed
    response1 = client.post(f"/activities/Chess Club/signup?email={email}")
    assert response1.status_code == 200
    
    # Second signup with same email should fail
    response2 = client.post(f"/activities/Chess Club/signup?email={email}")
    assert response2.status_code == 400


def test_signup_not_found():
    """Test signup to nonexistent activity returns 404."""
    response = client.post("/activities/Nonexistent Activity/signup?email=student@example.com")
    assert response.status_code == 404


def test_delete_success():
    """Test successful deletion of a participant from an activity."""
    email = "student@example.com"
    # First, sign up the student
    signup_response = client.post(f"/activities/Chess Club/signup?email={email}")
    assert signup_response.status_code == 200
    
    # Now delete the student
    delete_response = client.delete(f"/activities/Chess Club/signup?email={email}")
    assert delete_response.status_code == 200
    data = delete_response.json()
    assert "message" in data
    assert "removed" in data["message"].lower()
    # Verify the student was removed
    assert email not in activities["Chess Club"]["participants"]


def test_delete_not_registered():
    """Test deletion fails when student is not registered for the activity."""
    response = client.delete("/activities/Chess Club/signup?email=notregistered@example.com")
    assert response.status_code == 404


def test_delete_activity_not_found():
    """Test deletion from nonexistent activity returns 404."""
    response = client.delete("/activities/Nonexistent Activity/signup?email=student@example.com")
    assert response.status_code == 404
