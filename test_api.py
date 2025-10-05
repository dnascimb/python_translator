import requests
import pytest
import time
import subprocess
import signal
import os
from datetime import datetime

BASE_URL = "http://localhost:5001"

class TestTranslatorAPI:
    @classmethod
    def setup_class(cls):
        """Start the Flask app before running tests"""
        cls.server_process = subprocess.Popen(
            ["python3", "app.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        time.sleep(3)  # Give the server time to start

    @classmethod
    def teardown_class(cls):
        """Stop the Flask app after running tests"""
        if hasattr(cls, 'server_process'):
            cls.server_process.terminate()
            cls.server_process.wait()

    def test_status_endpoint(self):
        """Test the /status endpoint returns correct response"""
        response = requests.get(f"{BASE_URL}/status")

        assert response.status_code == 200
        data = response.json()

        assert "status" in data
        assert data["status"] == "ok"
        assert "timestamp" in data
        assert "service" in data
        assert data["service"] == "translator-api"

        # Verify timestamp is valid ISO format
        datetime.fromisoformat(data["timestamp"])

    def test_translate_endpoint_success(self):
        """Test the /translate endpoint with valid data"""
        payload = {
            "text_to_translate": "Hello world",
            "origin_language": "en",
            "target_language": "es"
        }

        response = requests.post(f"{BASE_URL}/translate", json=payload)

        assert response.status_code == 200
        data = response.json()

        assert "original_text" in data
        assert data["original_text"] == "Hello world"
        assert "translated_text" in data
        assert "origin_language" in data
        assert data["origin_language"] == "en"
        assert "target_language" in data
        assert data["target_language"] == "es"
        assert "timestamp" in data

        # Verify translation occurred (should be different from original)
        assert data["translated_text"] != data["original_text"]

        # Verify timestamp is valid ISO format
        datetime.fromisoformat(data["timestamp"])

    def test_translate_endpoint_missing_parameters(self):
        """Test the /translate endpoint with missing parameters"""
        payload = {
            "text_to_translate": "Hello world",
            "origin_language": "en"
            # Missing target_language
        }

        response = requests.post(f"{BASE_URL}/translate", json=payload)

        assert response.status_code == 400
        data = response.json()
        assert "error" in data
        assert "Missing required parameters" in data["error"]

    def test_translate_endpoint_no_json(self):
        """Test the /translate endpoint with no JSON data"""
        response = requests.post(f"{BASE_URL}/translate")

        # Flask returns 415 (Unsupported Media Type) when no Content-Type is provided
        assert response.status_code == 415

    def test_translate_endpoint_different_languages(self):
        """Test translation between different language pairs"""
        test_cases = [
            {
                "text": "Good morning",
                "from": "en",
                "to": "fr",
                "expected_different": True
            },
            {
                "text": "Hola",
                "from": "es",
                "to": "en",
                "expected_different": True
            }
        ]

        for case in test_cases:
            payload = {
                "text_to_translate": case["text"],
                "origin_language": case["from"],
                "target_language": case["to"]
            }

            response = requests.post(f"{BASE_URL}/translate", json=payload)

            assert response.status_code == 200
            data = response.json()

            if case["expected_different"]:
                assert data["translated_text"] != data["original_text"]

            assert data["origin_language"] == case["from"]
            assert data["target_language"] == case["to"]