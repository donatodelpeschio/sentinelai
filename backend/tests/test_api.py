"""
Test suite for SentinelAI backend
Run with: pytest tests/
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app

client = TestClient(app)


class TestHealthEndpoints:
    """Test health check and system status endpoints"""
    
    def test_root_endpoint(self):
        """Test root endpoint returns correct info"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "SentinelAI"
        assert data["version"] == "0.1.0"
        assert data["status"] == "running"
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "timestamp" in data
        assert "services" in data


class TestAnalysisEndpoints:
    """Test analysis-related endpoints"""
    
    def test_start_analysis_missing_path(self):
        """Test analysis fails without project path"""
        response = client.post("/analyze", json={
            "analysis_types": ["security"],
            "ollama_model": "llama3.2"
        })
        # Should fail validation
        assert response.status_code == 422
    
    def test_start_analysis_success(self):
        """Test successful analysis initiation"""
        response = client.post("/analyze", json={
            "project_path": "/analysis",
            "analysis_types": ["security", "logs"],
            "ollama_model": "llama3.2"
        })
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert "status" in data
    
    def test_get_analysis_status_not_found(self):
        """Test getting status of non-existent task"""
        response = client.get("/analyze/nonexistent-task-id")
        assert response.status_code == 404


class TestOllamaEndpoints:
    """Test Ollama integration endpoints"""
    
    def test_list_models(self):
        """Test listing available Ollama models"""
        # This might fail if Ollama is not running
        response = client.get("/ollama/models")
        # Accept both success and error (if Ollama not available)
        assert response.status_code in [200, 500]


# Placeholder for analyzer tests
class TestAnalyzers:
    """Test individual analyzer modules"""
    
    def test_log_analyzer_import(self):
        """Test log analyzer can be imported"""
        from analyzers.log_analyzer import LogAnalyzer
        assert LogAnalyzer is not None
    
    def test_security_analyzer_import(self):
        """Test security analyzer can be imported"""
        from analyzers.security_analyzer import SecurityAnalyzer
        assert SecurityAnalyzer is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
