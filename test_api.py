import requests
import pytest
import time
import subprocess
import signal
import os
import tempfile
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

    def create_test_audio_file(self):
        """Create a test audio file for speech-to-text testing"""
        # Create temporary audio file using macOS say command
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.aiff')
        temp_file.close()

        # Use macOS say command to create audio
        subprocess.run([
            'say', '-o', temp_file.name,
            'This is a test audio message for speech recognition'
        ], check=True)

        return temp_file.name

    def test_speech_to_text_endpoint_success(self):
        """Test the /speech-to-text endpoint with valid audio file"""
        audio_file_path = self.create_test_audio_file()

        try:
            with open(audio_file_path, 'rb') as audio_file:
                files = {'audio': ('test_audio.aiff', audio_file, 'audio/aiff')}
                response = requests.post(f"{BASE_URL}/speech-to-text", files=files)

            assert response.status_code == 200
            data = response.json()

            assert "transcribed_text" in data
            assert "detected_language" in data
            assert "duration" in data
            assert "timestamp" in data

            # Verify we got some transcribed text
            assert len(data["transcribed_text"].strip()) > 0

            # Should detect English
            assert data["detected_language"] == "en"

            # Verify timestamp is valid ISO format
            datetime.fromisoformat(data["timestamp"])

        finally:
            # Clean up test file
            if os.path.exists(audio_file_path):
                os.unlink(audio_file_path)

    def test_speech_to_text_endpoint_no_file(self):
        """Test the /speech-to-text endpoint with no audio file"""
        response = requests.post(f"{BASE_URL}/speech-to-text")

        assert response.status_code == 400
        data = response.json()
        assert "error" in data
        assert "No audio file provided" in data["error"]

    def test_speech_to_text_endpoint_empty_filename(self):
        """Test the /speech-to-text endpoint with empty filename"""
        files = {'audio': ('', b'dummy_content', 'audio/wav')}
        response = requests.post(f"{BASE_URL}/speech-to-text", files=files)

        assert response.status_code == 400
        data = response.json()
        assert "error" in data
        assert "No audio file selected" in data["error"]

    def test_speech_to_text_endpoint_unsupported_format(self):
        """Test the /speech-to-text endpoint with unsupported file format"""
        # Create a dummy text file with unsupported extension
        with tempfile.NamedTemporaryFile(delete=False, suffix='.txt') as temp_file:
            temp_file.write(b'This is not an audio file')
            temp_file_path = temp_file.name

        try:
            with open(temp_file_path, 'rb') as test_file:
                files = {'audio': ('test.txt', test_file, 'text/plain')}
                response = requests.post(f"{BASE_URL}/speech-to-text", files=files)

            assert response.status_code == 400
            data = response.json()
            assert "error" in data
            assert "Unsupported audio format" in data["error"]
            assert "Supported formats:" in data["error"]

        finally:
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)

    def test_speech_to_text_endpoint_with_language_hint(self):
        """Test the /speech-to-text endpoint with language parameter"""
        audio_file_path = self.create_test_audio_file()

        try:
            with open(audio_file_path, 'rb') as audio_file:
                files = {'audio': ('test_audio.aiff', audio_file, 'audio/aiff')}
                data = {'language': 'en'}
                response = requests.post(f"{BASE_URL}/speech-to-text", files=files, data=data)

            assert response.status_code == 200
            response_data = response.json()

            assert "transcribed_text" in response_data
            assert "detected_language" in response_data
            assert len(response_data["transcribed_text"].strip()) > 0

        finally:
            if os.path.exists(audio_file_path):
                os.unlink(audio_file_path)