# Translator API

A REST API service built with Flask that provides language translation and speech-to-text capabilities using Google Translate and OpenAI Whisper.

## Features

- **Status Endpoint**: Health check endpoint to verify service availability
- **Translation Endpoint**: Translate text between different languages using Google Translate
- **Speech-to-Text Endpoint**: Convert audio files to text using OpenAI Whisper
- **Error Handling**: Proper validation and error responses
- **Integration Tests**: Comprehensive test suite to ensure API reliability

## API Endpoints

### GET /status
Returns the health status of the service.

**Response:**
```json
{
  "status": "ok",
  "timestamp": "2025-10-05T01:00:06.680596",
  "service": "translator-api"
}
```

### POST /translate
Translates text from one language to another.

**Request Body:**
```json
{
  "text_to_translate": "Hello world",
  "origin_language": "en",
  "target_language": "es"
}
```

**Response:**
```json
{
  "original_text": "Hello world",
  "translated_text": "Hola Mundo",
  "origin_language": "en",
  "target_language": "es",
  "timestamp": "2025-10-05T01:13:25.249092"
}
```

### POST /speech-to-text
Converts audio files to text using OpenAI Whisper.

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Form fields:
  - `audio`: Audio file (required)
  - `language`: Language hint (optional, e.g., "en", "es")

**Supported Audio Formats:**
- .wav, .mp3, .m4a, .flac, .ogg, .webm, .mp4, .aiff, .aif

**Example using curl:**
```bash
curl -X POST http://localhost:5001/speech-to-text \
  -F "audio=@your_audio_file.wav" \
  -F "language=en"
```

**Response:**
```json
{
  "transcribed_text": "This is the transcribed text from the audio",
  "detected_language": "en",
  "duration": 3.5,
  "timestamp": "2025-10-05T01:16:46.453846"
}
```

## Setup and Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- macOS (tested on Darwin)

### Installation Steps

1. **Clone or download the project files to your workspace**

2. **Navigate to the project directory**
   ```bash
   cd translator
   ```

3. **Install dependencies**
   ```bash
   python3 -m pip install -r requirements.txt
   ```

4. **Start the API server**
   ```bash
   python3 app.py
   ```

   The API will start running on `http://localhost:5001`

### Dependencies

The project uses the following Python packages:

- `Flask==2.3.3` - Web framework for the REST API
- `googletrans==4.0.0rc1` - Google Translate integration
- `openai-whisper==20231117` - OpenAI Whisper for speech-to-text
- `pytest==7.4.2` - Testing framework
- `requests==2.31.0` - HTTP library for tests

## Usage Examples

### Check Service Status
```bash
curl http://localhost:5001/status
```

### Translate Text
```bash
curl -X POST http://localhost:5001/translate \
  -H "Content-Type: application/json" \
  -d '{
    "text_to_translate": "Hello world",
    "origin_language": "en",
    "target_language": "es"
  }'
```

### Convert Speech to Text
```bash
# Upload an audio file for transcription
curl -X POST http://localhost:5001/speech-to-text \
  -F "audio=@path/to/your/audio.wav"

# With optional language hint
curl -X POST http://localhost:5001/speech-to-text \
  -F "audio=@path/to/your/audio.wav" \
  -F "language=en"
```

### Supported Language Codes

Use standard ISO 639-1 language codes:
- `en` - English
- `es` - Spanish
- `fr` - French
- `de` - German
- `it` - Italian
- `pt` - Portuguese
- `zh` - Chinese
- And many more...

## Testing

Run the integration test suite to verify the API functionality:

```bash
pytest test_api.py -v
```

The tests will:
- Automatically start and stop the Flask server
- Test all endpoints (status, translate, speech-to-text) with various scenarios
- Validate error handling and edge cases
- Verify actual translation and speech-to-text functionality
- Create real audio files for authentic speech-to-text testing

## Project Structure

```
translator/
├── app.py              # Main Flask application
├── speech_to_text.py   # Speech-to-text service module
├── test_api.py         # Integration tests
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Environment Notes

This project is configured for:
- macOS (Darwin) environment
- Python 3.12+
- Local development on localhost:5001

## Troubleshooting

### Port 5000 Already in Use
If you encounter "Address already in use" for port 5000, the app is configured to use port 5001. On macOS, port 5000 is often used by AirPlay Receiver.

### Translation Errors
If translations fail, ensure you have an active internet connection as the service uses Google Translate's online API.

### Speech-to-Text Errors
- Ensure audio files are in supported formats (.wav, .mp3, .m4a, .flac, .ogg, .webm, .mp4, .aiff, .aif)
- First run may take longer as Whisper downloads the model (~140MB for base model)
- For better performance, consider using smaller models (tiny, base) vs larger ones (small, medium, large)

### Test Failures
If tests fail, make sure no other instance of the API is running and that port 5001 is available. Speech-to-text tests require macOS `say` command for generating test audio files.