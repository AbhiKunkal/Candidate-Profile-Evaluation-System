"""
API Endpoint Integration Tests

Tests for FastAPI endpoints to verify request/response handling.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


class TestHealthCheck:
    """Health check endpoint tests"""

    def test_root_endpoint(self):
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestEvaluateEndpoint:
    """POST /evaluate endpoint tests"""

    def test_valid_profile_creates_evaluation(self):
        """Valid profile should return 201 with evaluation"""
        payload = {
            "years_experience": 2,
            "num_projects": 3,
            "skill_match": "High",
            "learning_velocity": "Medium",
            "role_readiness": "Partially Ready"
        }
        response = client.post("/evaluate", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        assert "evaluation_id" in data
        assert "total_score" in data
        assert "fit_category" in data
        assert "explanation" in data

    def test_missing_field_returns_422(self):
        """Missing required field should return 422"""
        payload = {
            "years_experience": 2,
            # missing other fields
        }
        response = client.post("/evaluate", json=payload)
        assert response.status_code == 422

    def test_invalid_skill_match_returns_422(self):
        """Invalid enum value should return 422"""
        payload = {
            "years_experience": 2,
            "num_projects": 3,
            "skill_match": "Invalid",  # Not a valid option
            "learning_velocity": "Medium",
            "role_readiness": "Ready"
        }
        response = client.post("/evaluate", json=payload)
        assert response.status_code == 422

    def test_negative_experience_returns_422(self):
        """Negative values should return 422"""
        payload = {
            "years_experience": -1,
            "num_projects": 3,
            "skill_match": "High",
            "learning_velocity": "Medium",
            "role_readiness": "Ready"
        }
        response = client.post("/evaluate", json=payload)
        assert response.status_code == 422

    def test_case_sensitivity(self):
        """Should accept correct case for enum values"""
        payload = {
            "years_experience": 1,
            "num_projects": 1,
            "skill_match": "Low",
            "learning_velocity": "Low",
            "role_readiness": "Not Ready"
        }
        response = client.post("/evaluate", json=payload)
        assert response.status_code == 201


class TestGetEvaluationEndpoint:
    """GET /evaluations/{id} endpoint tests"""

    def test_get_existing_evaluation(self):
        """Should retrieve previously created evaluation"""
        # First create an evaluation
        payload = {
            "years_experience": 3,
            "num_projects": 2,
            "skill_match": "Medium",
            "learning_velocity": "High",
            "role_readiness": "Ready"
        }
        create_response = client.post("/evaluate", json=payload)
        evaluation_id = create_response.json()["evaluation_id"]

        # Then fetch it
        response = client.get(f"/evaluations/{evaluation_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["evaluation_id"] == evaluation_id
        assert "inputs" in data
        assert "scoring_breakdown" in data

    def test_get_nonexistent_evaluation_returns_404(self):
        """Non-existent ID should return 404"""
        response = client.get("/evaluations/99999")
        assert response.status_code == 404
