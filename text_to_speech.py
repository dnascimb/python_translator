import tempfile
import os
import subprocess
from flask import send_file

class TextToSpeechService:
    def __init__(self, rate=200, volume=0.9):
        """
        Initialize the text-to-speech service.
        Uses macOS 'say' command for text-to-speech conversion.

        Args:
            rate (int): Speech rate (words per minute)
            volume (float): Volume level (0.0 to 1.0)
        """
        self.rate = rate
        self.volume = volume
        self.default_voice = "Alex"  # Default macOS voice

    def generate_speech(self, text, voice_id=None, language='en'):
        """
        Convert text to speech and save as audio file using macOS 'say' command.

        Args:
            text (str): Text to convert to speech
            voice_id (str, optional): Voice name to use (e.g., "Alex", "Samantha")
            language (str): Language code (default: 'en')

        Returns:
            str: Path to the generated audio file
        """
        try:
            # Create temporary file for audio output
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.aiff')
            temp_path = temp_file.name
            temp_file.close()

            # Build say command
            cmd = ['say', '-o', temp_path]

            # Add voice if specified
            if voice_id:
                cmd.extend(['-v', voice_id])
            else:
                cmd.extend(['-v', self.default_voice])

            # Add rate if specified
            if self.rate:
                cmd.extend(['-r', str(self.rate)])

            # Add the text to speak
            cmd.append(text)

            # Execute the say command
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)

            return temp_path

        except subprocess.CalledProcessError as e:
            raise Exception(f"Text-to-speech conversion failed: {e.stderr}")
        except Exception as e:
            raise Exception(f"Text-to-speech conversion failed: {str(e)}")

    def get_available_voices(self):
        """
        Get list of available voices using macOS 'say -v ?' command.

        Returns:
            list: Available voice information
        """
        try:
            # Get list of voices using say command
            result = subprocess.run(['say', '-v', '?'], capture_output=True, text=True, check=True)

            voice_list = []
            for line in result.stdout.strip().split('\n'):
                if line.strip():
                    # Parse voice line format: "voice_name    language    # description"
                    parts = line.split('#', 1)
                    if len(parts) == 2:
                        voice_part = parts[0].strip()
                        description = parts[1].strip()

                        # Split voice name and language
                        voice_info_parts = voice_part.split()
                        if len(voice_info_parts) >= 2:
                            voice_name = voice_info_parts[0]
                            language = voice_info_parts[1]

                            voice_info = {
                                'name': voice_name,
                                'language': language,
                                'description': description
                            }
                            voice_list.append(voice_info)

            return voice_list

        except Exception as e:
            return []

    def get_voice_properties(self):
        """
        Get current voice properties.

        Returns:
            dict: Current rate and volume settings
        """
        return {
            'rate': self.rate,
            'volume': self.volume,
            'default_voice': self.default_voice
        }

    def set_voice_properties(self, rate=None, volume=None):
        """
        Update voice properties.

        Args:
            rate (int, optional): Speech rate (words per minute)
            volume (float, optional): Volume level (0.0 to 1.0)
        """
        if rate is not None:
            self.rate = rate
        if volume is not None:
            self.volume = volume

    def cleanup_temp_file(self, file_path):
        """
        Clean up temporary audio file.

        Args:
            file_path (str): Path to the temporary file to delete
        """
        try:
            if os.path.exists(file_path):
                os.unlink(file_path)
        except Exception:
            pass  # Ignore cleanup errors