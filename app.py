from flask import Flask, jsonify, request, send_file
from datetime import datetime
from googletrans import Translator
from speech_to_text import SpeechToTextService
from text_to_speech import TextToSpeechService
import os

app = Flask(__name__)
translator = Translator()
speech_service = SpeechToTextService()
tts_service = TextToSpeechService()

@app.route('/status', methods=['GET'])
def status():
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.utcnow().isoformat(),
        'service': 'translator-api'
    })

@app.route('/translate', methods=['POST'])
def translate():
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No JSON data provided'}), 400

    text_to_translate = data.get('text_to_translate')
    origin_language = data.get('origin_language')
    target_language = data.get('target_language')

    if not all([text_to_translate, origin_language, target_language]):
        return jsonify({
            'error': 'Missing required parameters: text_to_translate, origin_language, target_language'
        }), 400

    try:
        result = translator.translate(
            text_to_translate,
            src=origin_language,
            dest=target_language
        )

        return jsonify({
            'original_text': text_to_translate,
            'translated_text': result.text,
            'origin_language': origin_language,
            'target_language': target_language,
            'timestamp': datetime.utcnow().isoformat()
        })

    except Exception as e:
        return jsonify({
            'error': f'Translation failed: {str(e)}'
        }), 500

@app.route('/speech-to-text', methods=['POST'])
def speech_to_text():
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400

    audio_file = request.files['audio']

    if audio_file.filename == '':
        return jsonify({'error': 'No audio file selected'}), 400

    if not speech_service.validate_audio_file(audio_file.filename):
        return jsonify({
            'error': 'Unsupported audio format. Supported formats: ' +
                    ', '.join(speech_service.get_supported_audio_formats())
        }), 400

    # Optional language parameter
    language = request.form.get('language')

    try:
        result = speech_service.transcribe_audio(audio_file, language=language)

        return jsonify({
            'transcribed_text': result['text'],
            'detected_language': result['language'],
            'duration': result['duration'],
            'timestamp': datetime.utcnow().isoformat()
        })

    except Exception as e:
        return jsonify({
            'error': f'Speech-to-text conversion failed: {str(e)}'
        }), 500

@app.route('/text-to-speech', methods=['POST'])
def text_to_speech():
    data = request.get_json()

    if data is None:
        return jsonify({'error': 'No JSON data provided'}), 400

    text_to_speak = data.get('text_to_speak')

    if not text_to_speak:
        return jsonify({
            'error': 'Missing required parameter: text_to_speak'
        }), 400

    # Optional parameters
    voice_id = data.get('voice_id')
    language = data.get('language', 'en')
    rate = data.get('rate')
    volume = data.get('volume')

    try:
        # Set voice properties if provided
        if rate is not None or volume is not None:
            tts_service.set_voice_properties(rate=rate, volume=volume)

        # Generate speech audio file
        audio_file_path = tts_service.generate_speech(
            text_to_speak,
            voice_id=voice_id,
            language=language
        )

        # Return the audio file
        def cleanup_file():
            tts_service.cleanup_temp_file(audio_file_path)

        return send_file(
            audio_file_path,
            as_attachment=True,
            download_name='speech.aiff',
            mimetype='audio/aiff'
        )

    except Exception as e:
        return jsonify({
            'error': f'Text-to-speech conversion failed: {str(e)}'
        }), 500

@app.route('/voices', methods=['GET'])
def get_voices():
    """Get available voices for text-to-speech"""
    try:
        voices = tts_service.get_available_voices()
        properties = tts_service.get_voice_properties()

        return jsonify({
            'available_voices': voices,
            'current_properties': properties,
            'timestamp': datetime.utcnow().isoformat()
        })

    except Exception as e:
        return jsonify({
            'error': f'Failed to get voices: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)