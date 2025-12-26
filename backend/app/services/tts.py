"""
Text-to-Speech Service
Azure TTS with Bilingual Synthesis Support
"""
import logging
import re
from typing import Optional, List, Tuple
import azure.cognitiveservices.speech as speechsdk

from app.core.config import settings

logger = logging.getLogger(__name__)


# Voice mapping by language
VOICE_MAP = {
    "en": "en-GB-SoniaNeural",
    "zh": "zh-CN-XiaoxiaoNeural",
    "ja": "ja-JP-NanamiNeural",
    "ko": "ko-KR-SunHiNeural",
    "es": "es-ES-ElviraNeural",
    "hi": "hi-IN-SwaraNeural",
    "ar": "ar-SA-ZariyahNeural",
    "vi": "vi-VN-HoaiMyNeural",
    "th": "th-TH-PremwadeeNeural",
    "id": "id-ID-GadisNeural",
    "fr": "fr-FR-DeniseNeural",
    "de": "de-DE-KatjaNeural",
    "pt": "pt-BR-FranciscaNeural",
    "ru": "ru-RU-SvetlanaNeural",
    "it": "it-IT-ElsaNeural",
    "tr": "tr-TR-EmelNeural",
    "pl": "pl-PL-ZofiaNeural",
    "nl": "nl-NL-ColetteNeural",
}


class AzureTTS:
    """Azure Text-to-Speech service with bilingual support"""

    def __init__(self):
        self.speech_key = settings.AZURE_SPEECH_KEY
        self.region = settings.AZURE_SPEECH_REGION
        self.speech_config = speechsdk.SpeechConfig(
            subscription=self.speech_key,
            region=self.region
        )
        # Set output format to high-quality MP3
        self.speech_config.set_speech_synthesis_output_format(
            speechsdk.SpeechSynthesisOutputFormat.Audio16Khz32KBitRateMonoMp3
        )

    def _parse_bilingual_markers(self, text: str, native_language: Optional[str] = None) -> List[Tuple[str, str]]:
        """
        Parse [EN]...[/EN] and [L1]...[/L1] markers from LLM output.
        Returns list of (text, language_code) tuples.

        Args:
            text: Text with bilingual markers
            native_language: Native language code for L1 segments (e.g., 'zh', 'ja', 'es')
        """
        # Pattern to match [EN]...[/EN] and [L1]...[/L1] blocks
        pattern = re.compile(r'\[(EN|L1)\](.*?)\[/\1\]', re.DOTALL | re.IGNORECASE)

        segments = []
        last_end = 0

        for match in pattern.finditer(text):
            # Add any text between markers as English (fallback)
            if match.start() > last_end:
                between_text = text[last_end:match.start()].strip()
                if between_text:
                    segments.append((between_text, 'en'))

            tag = match.group(1).upper()
            content = match.group(2).strip()

            if content:
                if tag == 'EN':
                    segments.append((content, 'en'))
                elif tag == 'L1' and native_language:
                    segments.append((content, native_language))
                else:
                    # No native language specified, use English
                    segments.append((content, 'en'))

            last_end = match.end()

        # Add any remaining text after last marker
        if last_end < len(text):
            remaining = text[last_end:].strip()
            if remaining:
                segments.append((remaining, 'en'))

        # If no markers found, return original text as English
        if not segments:
            return [(text, 'en')]

        return segments

    def _build_ssml(self, segments: List[Tuple[str, str]]) -> str:
        """
        Build SSML from text segments with appropriate voices.

        Args:
            segments: List of (text, language_code) tuples

        Returns:
            SSML string
        """
        ssml_parts = ['<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">']

        for text, lang_code in segments:
            voice = VOICE_MAP.get(lang_code, VOICE_MAP["en"])
            ssml_parts.append(f'<voice name="{voice}">{text}</voice>')

        ssml_parts.append('</speak>')

        return ''.join(ssml_parts)

    async def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        native_language: Optional[str] = None,
        rate: str = "+0%",
        pitch: str = "+0Hz"
    ) -> bytes:
        """
        Synthesize speech from text with bilingual support.

        Args:
            text: Text to synthesize (may contain [EN]...[/EN] and [L1]...[/L1] markers)
            voice: Specific voice name (overrides language detection)
            native_language: Native language code for L1 segments
            rate: Speech rate (e.g., "+10%", "-15%")
            pitch: Speech pitch (e.g., "+2Hz", "-5Hz")

        Returns:
            Audio bytes (MP3 format)
        """
        try:
            # Check for bilingual markers
            has_markers = '[EN]' in text or '[L1]' in text

            if has_markers and native_language:
                # Bilingual synthesis
                logger.info(f"Bilingual TTS: text_length={len(text)}, native_lang={native_language}")
                segments = self._parse_bilingual_markers(text, native_language)
                ssml = self._build_ssml(segments)
                logger.info(f"Generated SSML with {len(segments)} segments")
            else:
                # Single-language synthesis
                selected_voice = voice if voice else settings.AZURE_TTS_DEFAULT_VOICE
                logger.info(f"Single-language TTS: voice={selected_voice}, text_length={len(text)}")

                # Build simple SSML
                ssml = f'''
                <speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">
                    <voice name="{selected_voice}">
                        <prosody rate="{rate}" pitch="{pitch}">
                            {text}
                        </prosody>
                    </voice>
                </speak>
                '''

            # Synthesize using Azure Speech SDK
            synthesizer = speechsdk.SpeechSynthesizer(
                speech_config=self.speech_config,
                audio_config=None  # Output to memory
            )

            result = synthesizer.speak_ssml_async(ssml).get()

            if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                audio_data = result.audio_data
                logger.info(f"TTS synthesis completed: {len(audio_data)} bytes")
                return audio_data
            elif result.reason == speechsdk.ResultReason.Canceled:
                cancellation = result.cancellation_details
                logger.error(f"TTS synthesis canceled: {cancellation.reason}")
                if cancellation.reason == speechsdk.CancellationReason.Error:
                    logger.error(f"Error details: {cancellation.error_details}")
                raise Exception(f"TTS synthesis failed: {cancellation.reason}")
            else:
                raise Exception(f"TTS synthesis failed with reason: {result.reason}")

        except Exception as e:
            logger.error(f"Azure TTS synthesis error: {e}")
            raise Exception(f"TTS service error: {str(e)}")

    def get_supported_voices(self) -> dict:
        """Get supported voice mapping"""
        return VOICE_MAP.copy()


# Singleton instance
_tts_instance: Optional[AzureTTS] = None


def get_tts() -> AzureTTS:
    """Get or create TTS service instance"""
    global _tts_instance
    if _tts_instance is None:
        _tts_instance = AzureTTS()
    return _tts_instance
