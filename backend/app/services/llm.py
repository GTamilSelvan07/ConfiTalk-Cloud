"""
LLM Service
Google Gemini 2.5 Flash Integration with Bilingual Coaching
"""
import logging
from typing import Optional, Dict, List
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

from app.core.config import settings

logger = logging.getLogger(__name__)


# Bilingual coaching configurations
BILINGUAL_RATIOS = {
    "beginner": {"english": 0.5, "native": 0.5},
    "intermediate": {"english": 0.75, "native": 0.25},
    "advanced": {"english": 0.95, "native": 0.05},
}

# Cultural region focus areas
REGIONAL_CONTEXTS = {
    "east_asian": {
        "background": "East Asian (Chinese, Japanese, Korean)",
        "challenges": ["article usage", "verb tense consistency", "spontaneous elaboration"],
        "strengths": ["strong vocabulary", "excellent grammar foundation"],
    },
    "south_asian": {
        "background": "South Asian (Hindi, Urdu, Bengali, Tamil)",
        "challenges": ["accent clarity", "pace control", "filler word reduction"],
        "strengths": ["natural fluency", "rich storytelling"],
    },
    "middle_eastern": {
        "background": "Middle Eastern (Arabic, Persian, Turkish)",
        "challenges": ["P/B pronunciation", "vowel clarity", "directness in expression"],
        "strengths": ["elaborate expression", "strong narrative skills"],
    },
    "southeast_asian": {
        "background": "Southeast Asian (Vietnamese, Thai, Indonesian)",
        "challenges": ["final consonants", "consonant clusters", "confidence building"],
        "strengths": ["polite communication", "cultural adaptability"],
    },
    "latin_american": {
        "background": "Latin American (Spanish, Portuguese)",
        "challenges": ["false cognates", "th sounds", "vowel reduction"],
        "strengths": ["natural expressiveness", "good rhythm"],
    },
}


class GeminiLLM:
    """Google Gemini LLM service for IELTS coaching"""

    def __init__(self):
        genai.configure(api_key=settings.GOOGLE_AI_API_KEY)
        self.model_name = settings.GEMINI_MODEL
        self.temperature = settings.GEMINI_TEMPERATURE
        self.max_tokens = settings.GEMINI_MAX_TOKENS

        # Configure safety settings
        self.safety_settings = {
            HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
        }

        self.model = genai.GenerativeModel(
            model_name=self.model_name,
            safety_settings=self.safety_settings,
        )

    def _get_bilingual_instruction(self, native_language: Optional[str], level: str) -> str:
        """Generate bilingual instruction based on level"""
        if not native_language or native_language == "English":
            return ""

        ratio = BILINGUAL_RATIOS.get(level, BILINGUAL_RATIOS["intermediate"])

        if level == "beginner":
            return f"""
*** CRITICAL: BILINGUAL OUTPUT FORMAT REQUIRED ***

You MUST output text using [EN] and [L1] tags for bilingual TTS synthesis.
Student speaks {native_language} - BEGINNER level ({int(ratio['english']*100)}% English, {int(ratio['native']*100)}% {native_language}).

REQUIRED FORMAT - USE THESE EXACT TAGS:
[EN]English text here[/EN] [L1]{native_language} text here[/L1]

EXAMPLE OUTPUT:
[EN]Great job![/EN] [L1]做得很好！[/L1] [EN]Your pronunciation was good.[/EN] [L1]发音很好。[/L1]

BEGINNER RULES:
- Every English sentence should be followed by {native_language} translation in [L1] tags
- Grammar explanations in {native_language}
- Encouragement in {native_language} feels more personal
- Keep it warm and supportive!

*** DO NOT forget the [EN][/EN] and [L1][/L1] tags - they are REQUIRED for audio ***
"""
        elif level == "intermediate":
            return f"""
*** CRITICAL: BILINGUAL OUTPUT FORMAT REQUIRED ***

You MUST output text using [EN] and [L1] tags for bilingual TTS synthesis.
Student speaks {native_language} - INTERMEDIATE level ({int(ratio['english']*100)}% English, {int(ratio['native']*100)}% {native_language}).

REQUIRED FORMAT - USE THESE EXACT TAGS:
[EN]English text here[/EN] [L1]{native_language} text here[/L1]

EXAMPLE OUTPUT:
[EN]That was a good response! Your fluency is improving. One tip: try using 'however' instead of 'but'.[/EN] [L1]'however'更正式。[/L1]

INTERMEDIATE RULES:
- Mostly English with [EN] tags
- Use [L1] tags for: complex grammar explanations, key vocabulary, important points
- Challenge them but support with {native_language} when explaining difficult concepts

*** DO NOT forget the [EN][/EN] and [L1][/L1] tags - they are REQUIRED for audio ***
"""
        else:  # advanced
            return f"""
ENGLISH IMMERSION (95-100% English):
This student speaks {native_language} but is ADVANCED - full English immersion.

FORMAT RULES:
- Use [EN]...[/EN] tags for all content
- Only use [L1]...[/L1] for cultural idiom comparisons (rare)

ADVANCED RULES:
- Speak entirely in English
- Use sophisticated vocabulary and idioms
- Push them to express complex ideas
"""

    def _get_regional_context(self, region: Optional[str]) -> str:
        """Get cultural context for region"""
        if not region or region not in REGIONAL_CONTEXTS:
            return ""

        ctx = REGIONAL_CONTEXTS[region]
        return f"""
STUDENT CULTURAL CONTEXT:
- Background: {ctx['background']}
- Common challenges: {', '.join(ctx['challenges'])}
- Strengths to leverage: {', '.join(ctx['strengths'])}

Tailor your coaching to address these specific needs.
"""

    async def brainstorm(
        self,
        topic: str,
        thoughts: str,
        persona: Optional[Dict] = None,
        level: str = "intermediate",
        native_language: Optional[str] = None,
        region: Optional[str] = None
    ) -> str:
        """
        Help student brainstorm ideas for IELTS topic.

        Args:
            topic: IELTS speaking topic
            thoughts: Student's initial thoughts
            persona: Coaching persona/style
            level: Proficiency level (beginner/intermediate/advanced)
            native_language: Student's native language
            region: Cultural region

        Returns:
            Brainstorming guidance text
        """
        try:
            bilingual_instruction = self._get_bilingual_instruction(native_language, level)
            regional_context = self._get_regional_context(region)

            prompt = f"""You're an encouraging IELTS speaking coach having a quick brainstorming chat.

{regional_context}

Topic: {topic}

Student's thoughts: {thoughts}

{bilingual_instruction}

Respond conversationally:
- Acknowledge their idea first: "Nice!", "Good thinking!"
- Suggest 2 related angles they could explore
- Drop 2-3 useful vocabulary words naturally
- End with a curious follow-up question

Keep under 80 words. Sound like a supportive friend.
"""

            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=self.temperature,
                    max_output_tokens=self.max_tokens,
                )
            )

            return response.text.strip()

        except Exception as e:
            logger.error(f"Gemini brainstorm failed: {e}")
            raise Exception(f"LLM service error: {str(e)}")

    async def get_phrases(
        self,
        topic: str,
        input_text: Optional[str],
        persona: Optional[Dict] = None,
        level: str = "intermediate",
        native_language: Optional[str] = None,
        region: Optional[str] = None
    ) -> str:
        """
        Generate useful phrases for topic.

        Args:
            topic: IELTS speaking topic
            input_text: Student's brainstorm input
            persona: Coaching persona
            level: Proficiency level
            native_language: Student's native language
            region: Cultural region

        Returns:
            List of useful phrases with explanations
        """
        try:
            bilingual_instruction = self._get_bilingual_instruction(native_language, level)
            regional_context = self._get_regional_context(region)

            user_context = ""
            if input_text:
                user_context = f"\n\nStudent shared: \"{input_text}\"\nProvide phrases that help express these ideas better."

            prompt = f"""You're a friendly IELTS tutor sharing useful phrases.

{regional_context}

Topic: {topic}{user_context}

{bilingual_instruction}

Share 3 high-scoring phrases:
- Give each phrase in quotes
- Show a quick example of how to use it
- Explain briefly why it scores well

Keep under 120 words. Make it feel like sharing helpful tips with a friend.
"""

            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=self.temperature,
                    max_output_tokens=self.max_tokens,
                )
            )

            return response.text.strip()

        except Exception as e:
            logger.error(f"Gemini phrases failed: {e}")
            raise Exception(f"LLM service error: {str(e)}")

    async def get_feedback(
        self,
        response: str,
        persona: Optional[Dict] = None,
        level: str = "intermediate",
        native_language: Optional[str] = None,
        region: Optional[str] = None
    ) -> str:
        """
        Provide conversational feedback on speaking response.

        Args:
            response: Student's speaking response transcript
            persona: Coaching persona
            level: Proficiency level
            native_language: Student's native language
            region: Cultural region

        Returns:
            Feedback text with encouragement and tips
        """
        try:
            bilingual_instruction = self._get_bilingual_instruction(native_language, level)
            regional_context = self._get_regional_context(region)

            prompt = f"""You're a friendly IELTS coach giving conversational feedback.

{regional_context}

Student's response: {response}

{bilingual_instruction}

Provide warm feedback (under 120 words):
1. Start with genuine encouragement about something specific they did well
2. Give estimated band score (most students score 5.5-7.0)
3. One clear improvement tip with a concrete example
4. End with encouraging words

Sound like a supportive friend who happens to be an IELTS expert.
"""

            response_obj = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=self.temperature,
                    max_output_tokens=self.max_tokens,
                )
            )

            return response_obj.text.strip()

        except Exception as e:
            logger.error(f"Gemini feedback failed: {e}")
            raise Exception(f"LLM service error: {str(e)}")

    async def evaluate_ielts(
        self,
        transcript: str,
        topic: str,
        level: str = "intermediate",
        native_language: Optional[str] = None
    ) -> Dict:
        """
        Evaluate transcript using IELTS criteria with LLM.
        This is used by the IELTS evaluator service.

        Args:
            transcript: Speaking transcript
            topic: IELTS topic
            level: Proficiency level
            native_language: Student's native language

        Returns:
            Dict with evaluation results (parsed from JSON response)
        """
        try:
            # Import the prompt generator from ielts service
            from app.services.ielts import get_llm_evaluation_prompt

            prompt = get_llm_evaluation_prompt(topic, transcript, native_language, level)

            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.3,  # Lower temperature for consistency
                    max_output_tokens=2048,
                )
            )

            # Parse JSON response
            import json
            response_text = response.text.strip()

            # Extract JSON from markdown code blocks if present
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()

            evaluation = json.loads(response_text)
            return evaluation

        except Exception as e:
            logger.error(f"Gemini IELTS evaluation failed: {e}")
            raise Exception(f"LLM evaluation error: {str(e)}")


# Singleton instance
_llm_instance: Optional[GeminiLLM] = None


def get_llm() -> GeminiLLM:
    """Get or create LLM service instance"""
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = GeminiLLM()
    return _llm_instance
