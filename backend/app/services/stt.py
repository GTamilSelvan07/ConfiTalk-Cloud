"""
Speech-to-Text Service
Deepgram Nova-3 Integration
"""
import logging
from typing import Optional, Dict
from deepgram import DeepgramClient, PrerecordedOptions

from app.core.config import settings

logger = logging.getLogger(__name__)


class DeepgramSTT:
    """Deepgram Speech-to-Text service"""

    def __init__(self):
        self.client = DeepgramClient(settings.DEEPGRAM_API_KEY)
        self.model = settings.DEEPGRAM_MODEL

    async def transcribe(
        self,
        audio: bytes,
        language: Optional[str] = None,
        detect_language: bool = True
    ) -> Dict:
        """
        Transcribe audio using Deepgram Nova-3.

        Args:
            audio: Audio bytes (any format supported by Deepgram)
            language: Language code (e.g., 'en', 'zh', 'es'). None for auto-detect.
            detect_language: Enable language detection

        Returns:
            Dict with keys:
                - text: Transcribed text
                - language: Detected/specified language
                - confidence: Transcription confidence (0-1)
                - words: List of word-level timestamps (optional)
                - duration: Audio duration in seconds
        """
        try:
            logger.info(f"Transcribing {len(audio)} bytes with Deepgram {self.model}")

            # Configure options
            options = PrerecordedOptions(
                model=self.model,
                language=language if language else None,
                detect_language=detect_language if not language else False,
                smart_format=True,  # Automatic formatting (punctuation, etc.)
                punctuate=True,
                paragraphs=False,
                utterances=False,
                diarize=False,  # Speaker diarization (multi-speaker)
            )

            # Create payload
            payload = {"buffer": audio}

            # Transcribe
            response = self.client.listen.prerecorded.v("1").transcribe_file(
                payload, options
            )

            # Extract results
            results = response.results
            if not results or not results.channels:
                logger.warning("No transcription results from Deepgram")
                return {
                    "text": "",
                    "language": language or "en",
                    "confidence": 0.0,
                    "words": [],
                    "duration": 0.0
                }

            channel = results.channels[0]
            alternatives = channel.alternatives

            if not alternatives:
                logger.warning("No alternative transcriptions")
                return {
                    "text": "",
                    "language": language or "en",
                    "confidence": 0.0,
                    "words": [],
                    "duration": 0.0
                }

            best = alternatives[0]

            # Get detected language if available
            detected_language = language
            if detect_language and hasattr(results, 'languages') and results.languages:
                detected_language = results.languages[0].language

            # Get duration
            duration = results.metadata.duration if results.metadata else 0.0

            result = {
                "text": best.transcript,
                "language": detected_language or "en",
                "confidence": best.confidence,
                "words": [
                    {
                        "word": w.word,
                        "start": w.start,
                        "end": w.end,
                        "confidence": w.confidence
                    }
                    for w in (best.words or [])
                ] if best.words else [],
                "duration": duration
            }

            logger.info(f"Transcribed: '{result['text'][:100]}...' (lang={result['language']}, conf={result['confidence']:.2f})")

            return result

        except Exception as e:
            logger.error(f"Deepgram transcription failed: {e}")
            raise Exception(f"STT service error: {str(e)}")


# Singleton instance
_stt_instance: Optional[DeepgramSTT] = None


def get_stt() -> DeepgramSTT:
    """Get or create STT service instance"""
    global _stt_instance
    if _stt_instance is None:
        _stt_instance = DeepgramSTT()
    return _stt_instance
