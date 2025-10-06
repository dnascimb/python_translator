from flask import Flask, jsonify, request
from datetime import datetime
from googletrans import Translator
from speech_to_text import SpeechToTextService

app = Flask(__name__)
translator = Translator()
speech_service = SpeechToTextService()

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

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)