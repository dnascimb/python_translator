import whisper
import os
import tempfile
from werkzeug.datastructures import FileStorage

class SpeechToTextService:
    def __init__(self, model_name="base"):
        """
        Initialize the Whisper model for speech-to-text conversion.

        Args:
            model_name (str): Whisper model to use (tiny, base, small, medium, large)
        """
        self.model = whisper.load_model(model_name)

    def transcribe_audio(self, audio_file, language=None):
        """
        Transcribe audio to text using Whisper.

        Args:
            audio_file: Audio file (FileStorage object or file path)
            language (str, optional): Language code for transcription (e.g., 'en', 'es')

        Returns:
            dict: Transcription result containing text and metadata
        """
        temp_path = None
        try:
            # Handle FileStorage objects (from Flask uploads)
            if isinstance(audio_file, FileStorage):
                # Create temporary file
                with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_file:
                    audio_file.save(temp_file.name)
                    temp_path = temp_file.name
                    file_to_transcribe = temp_path
            else:
                # Assume it's a file path
                file_to_transcribe = audio_file

            # Transcribe with Whisper
            transcribe_options = {}
            if language:
                transcribe_options['language'] = language

            result = self.model.transcribe(file_to_transcribe, **transcribe_options)

            return {
                'text': result['text'].strip(),
                'language': result.get('language', 'unknown'),
                'segments': result.get('segments', []),
                'duration': result.get('duration', 0)
            }

        except Exception as e:
            raise Exception(f"Speech-to-text conversion failed: {str(e)}")

        finally:
            # Clean up temporary file
            if temp_path and os.path.exists(temp_path):
                os.unlink(temp_path)

    def get_supported_audio_formats(self):
        """
        Get list of supported audio formats.

        Returns:
            list: Supported audio file extensions
        """
        return ['.wav', '.mp3', '.m4a', '.flac', '.ogg', '.webm', '.mp4', '.aiff', '.aif']

    def validate_audio_file(self, filename):
        """
        Validate if the uploaded file has a supported audio format.

        Args:
            filename (str): Name of the uploaded file

        Returns:
            bool: True if format is supported, False otherwise
        """
        if not filename:
            return False

        extension = os.path.splitext(filename.lower())[1]
        return extension in self.get_supported_audio_formats()