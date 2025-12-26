"""
IELTS Evaluator Service
Ported from local version with cloud adaptations
Uses both heuristic analysis and LLM-enhanced evaluation
"""
import re
import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# Official IELTS Band Descriptors (condensed for LLM prompts)
IELTS_BAND_DESCRIPTORS = {
    "fluency_coherence": {
        9: "Fluent with only very occasional repetition or self-correction. Any hesitation is content-related only.",
        8: "Fluent with only very occasional repetition or self-correction. Hesitation may occasionally be used to find words/grammar.",
        7: "Able to keep going and readily produce long turns without noticeable effort.",
        6: "Willing to produce long turns. Coherence may be lost at times due to hesitation/repetition/self-correction.",
        5: "Usually able to keep going but relies on repetition/self-correction and/or slow speech.",
        4: "Unable to keep going without noticeable pauses. Speech may be slow with frequent repetition.",
    },
    "lexical_resource": {
        9: "Total flexibility and precise use in all contexts.",
        8: "Wide resource, readily and flexibly used to discuss all topics and convey precise meaning.",
        7: "Resource flexibly used to discuss a variety of topics.",
        6: "Resource sufficient to discuss topics at length.",
        5: "Resource sufficient to discuss familiar and unfamiliar topics but with limited flexibility.",
        4: "Resource sufficient for familiar topics but only basic meaning on unfamiliar topics.",
    },
    "grammatical_range_accuracy": {
        9: "Structures are precise and accurate at all times.",
        8: "Wide range of structures, flexibly used. Majority of sentences are error-free.",
        7: "A range of structures flexibly used. Error-free sentences are frequent.",
        6: "Mix of short and complex sentence forms with limited flexibility.",
        5: "Basic sentence forms fairly well controlled.",
        4: "Can produce basic sentence forms and some short utterances are error-free.",
    },
    "pronunciation": {
        9: "Uses full range of phonological features to convey precise and/or subtle meaning.",
        8: "Wide range of phonological features to convey precise/subtle meaning.",
        7: "Displays all positive features of Band 6, and some, but not all, of Band 8.",
        6: "Uses a range of phonological features with mixed control.",
        5: "Displays all positive features of Band 4, and some, but not all, of Band 6.",
        4: "Uses some acceptable phonological features but range is limited.",
    }
}


@dataclass
class CriterionScore:
    """Score for a single IELTS criterion"""
    criterion: str
    band: float
    descriptor: str
    evidence: List[str]
    improvements: List[str]


@dataclass
class IELTSEvaluation:
    """Complete IELTS Speaking evaluation"""
    overall_band: float
    fluency_coherence: CriterionScore
    lexical_resource: CriterionScore
    grammatical_range_accuracy: CriterionScore
    pronunciation: CriterionScore
    summary: str
    strengths: List[str]
    areas_to_improve: List[str]


class IELTSEvaluator:
    """
    Evaluates speaking responses against official IELTS band descriptors.
    Provides heuristic analysis that can be enhanced with LLM evaluation.
    """

    # Common discourse markers by sophistication
    BASIC_MARKERS = {'and', 'but', 'so', 'because', 'then', 'also', 'like'}
    INTERMEDIATE_MARKERS = {'however', 'although', 'therefore', 'furthermore', 'moreover',
                           'nevertheless', 'consequently', 'in addition', 'on the other hand'}
    ADVANCED_MARKERS = {'notwithstanding', 'henceforth', 'thus', 'whereby', 'insofar as'}

    # Vocabulary sophistication indicators
    ACADEMIC_VOCABULARY = {
        'significant', 'considerable', 'fundamental', 'comprehensive', 'substantial',
        'inevitable', 'prevalent', 'predominant', 'subsequent', 'preliminary',
        'facilitate', 'enhance', 'implement', 'demonstrate', 'contribute',
    }

    def __init__(self, native_language: Optional[str] = None, level: str = "intermediate"):
        self.native_language = native_language
        self.level = level

    def analyze_transcript(self, transcript: str, duration_seconds: int = 120) -> IELTSEvaluation:
        """
        Analyze a speaking transcript and provide IELTS-style evaluation.

        Args:
            transcript: Speaking response transcript
            duration_seconds: Duration of response in seconds

        Returns:
            IELTSEvaluation object
        """
        # Basic metrics
        words = transcript.split()
        word_count = len(words)
        sentences = re.split(r'[.!?]+', transcript)
        sentences = [s.strip() for s in sentences if s.strip()]

        wpm = (word_count / duration_seconds) * 60 if duration_seconds > 0 else 0

        # Analyze each criterion
        fluency_score = self._analyze_fluency(transcript, wpm, sentences)
        lexical_score = self._analyze_lexical(transcript, words)
        grammar_score = self._analyze_grammar(transcript, sentences)
        pronunciation_score = self._estimate_pronunciation(fluency_score.band)

        # Calculate overall band (average rounded to nearest 0.5)
        raw_average = (
            fluency_score.band +
            lexical_score.band +
            grammar_score.band +
            pronunciation_score.band
        ) / 4
        overall_band = round(raw_average * 2) / 2

        # Generate summary
        summary = self._generate_summary(overall_band, fluency_score, lexical_score, grammar_score)
        strengths = self._extract_strengths(fluency_score, lexical_score, grammar_score, pronunciation_score)
        areas_to_improve = self._extract_improvements(fluency_score, lexical_score, grammar_score, pronunciation_score)

        return IELTSEvaluation(
            overall_band=overall_band,
            fluency_coherence=fluency_score,
            lexical_resource=lexical_score,
            grammatical_range_accuracy=grammar_score,
            pronunciation=pronunciation_score,
            summary=summary,
            strengths=strengths,
            areas_to_improve=areas_to_improve
        )

    def _analyze_fluency(self, transcript: str, wpm: float, sentences: List[str]) -> CriterionScore:
        """Analyze Fluency and Coherence"""
        evidence = []
        improvements = []

        band = 5.0

        # Speech rate
        if wpm >= 130:
            band += 1.0
            evidence.append(f"Excellent pace ({int(wpm)} words/min)")
        elif wpm >= 100:
            band += 0.5
            evidence.append(f"Good pace ({int(wpm)} words/min)")
        elif wpm < 70:
            band -= 0.5
            improvements.append("Practice speaking at a faster, more natural pace")

        # Discourse markers
        transcript_lower = transcript.lower()
        intermediate_count = sum(1 for m in self.INTERMEDIATE_MARKERS if m in transcript_lower)
        advanced_count = sum(1 for m in self.ADVANCED_MARKERS if m in transcript_lower)

        if advanced_count >= 2:
            band += 1.0
            evidence.append(f"Sophisticated discourse markers ({advanced_count} advanced)")
        elif intermediate_count >= 3:
            band += 0.5
            evidence.append(f"Good range of connectors ({intermediate_count} intermediate)")
        else:
            band -= 0.5
            improvements.append("Use more discourse markers: 'however', 'furthermore', 'consequently'")

        band = max(4.0, min(8.5, band))
        descriptor = self._get_band_descriptor("fluency_coherence", band)

        return CriterionScore(
            criterion="Fluency and Coherence",
            band=band,
            descriptor=descriptor,
            evidence=evidence,
            improvements=improvements
        )

    def _analyze_lexical(self, transcript: str, words: List[str]) -> CriterionScore:
        """Analyze Lexical Resource"""
        evidence = []
        improvements = []

        band = 5.0

        clean_words = [w.lower().strip('.,!?;:') for w in words if len(w) > 2]
        unique_words = set(clean_words)

        # Type-Token Ratio
        ttr = len(unique_words) / max(len(clean_words), 1)
        if ttr >= 0.55:
            band += 1.0
            evidence.append(f"Excellent vocabulary variety ({len(unique_words)} unique words)")
        elif ttr >= 0.45:
            band += 0.5
            evidence.append(f"Good vocabulary range ({len(unique_words)} unique words)")
        elif ttr < 0.35:
            band -= 0.5
            improvements.append("Expand vocabulary - use more varied words")

        # Academic vocabulary
        transcript_lower = transcript.lower()
        academic_count = sum(1 for v in self.ACADEMIC_VOCABULARY if v in transcript_lower)
        if academic_count >= 5:
            band += 1.0
            evidence.append(f"Strong academic vocabulary ({academic_count} sophisticated terms)")
        elif academic_count >= 2:
            band += 0.5
        else:
            improvements.append("Incorporate more sophisticated vocabulary")

        band = max(4.0, min(8.5, band))
        descriptor = self._get_band_descriptor("lexical_resource", band)

        return CriterionScore(
            criterion="Lexical Resource",
            band=band,
            descriptor=descriptor,
            evidence=evidence,
            improvements=improvements
        )

    def _analyze_grammar(self, transcript: str, sentences: List[str]) -> CriterionScore:
        """Analyze Grammatical Range and Accuracy"""
        evidence = []
        improvements = []

        band = 5.0

        # Complex structures
        complex_patterns = {
            'relative_clauses': r'\b(which|who|whom|whose|where|when|that)\s+\w+',
            'conditionals': r'\b(if|unless|provided|whether)\s+.*?(would|could|might)',
            'passive_voice': r'\b(is|are|was|were|been)\s+\w+ed\b',
        }

        complex_count = sum(len(re.findall(p, transcript, re.IGNORECASE)) for p in complex_patterns.values())
        structure_ratio = complex_count / max(len(sentences), 1)

        if structure_ratio >= 1.5:
            band += 1.0
            evidence.append(f"Wide range of complex structures ({complex_count} instances)")
        elif structure_ratio >= 0.8:
            band += 0.5
        elif structure_ratio < 0.3:
            band -= 0.5
            improvements.append("Use more complex sentence structures")

        band = max(4.0, min(8.5, band))
        descriptor = self._get_band_descriptor("grammatical_range_accuracy", band)

        return CriterionScore(
            criterion="Grammatical Range and Accuracy",
            band=band,
            descriptor=descriptor,
            evidence=evidence,
            improvements=improvements
        )

    def _estimate_pronunciation(self, fluency_band: float) -> CriterionScore:
        """Estimate pronunciation (correlated with fluency)"""
        band = fluency_band
        evidence = ["Pronunciation estimated based on fluency (audio analysis recommended)"]
        improvements = ["Practice pronunciation with native speakers or audio tools"]

        descriptor = self._get_band_descriptor("pronunciation", band)

        return CriterionScore(
            criterion="Pronunciation",
            band=band,
            descriptor=descriptor,
            evidence=evidence,
            improvements=improvements
        )

    def _get_band_descriptor(self, criterion: str, band: float) -> str:
        """Get official band descriptor"""
        descriptors = IELTS_BAND_DESCRIPTORS.get(criterion, {})
        rounded_band = round(band)
        return descriptors.get(rounded_band, descriptors.get(6, "No descriptor available"))

    def _generate_summary(self, overall: float, fluency: CriterionScore,
                         lexical: CriterionScore, grammar: CriterionScore) -> str:
        """Generate overall assessment summary"""
        if overall >= 7.5:
            level = "excellent"
        elif overall >= 6.5:
            level = "good"
        elif overall >= 5.5:
            level = "moderate"
        else:
            level = "developing"

        return f"Overall Band {overall:.1f}: {level.capitalize()} performance."

    def _extract_strengths(self, *scores: CriterionScore) -> List[str]:
        """Extract strengths"""
        strengths = []
        for score in scores:
            if score.band >= 6.5:
                strengths.extend(score.evidence[:2])
        return strengths[:5]

    def _extract_improvements(self, *scores: CriterionScore) -> List[str]:
        """Extract improvements"""
        improvements = []
        for score in scores:
            improvements.extend(score.improvements)
        return improvements[:5]


def get_llm_evaluation_prompt(topic: str, transcript: str, native_language: Optional[str] = None,
                              level: str = "intermediate") -> str:
    """
    Generate prompt for LLM-based IELTS evaluation.
    This ensures evaluation against official IELTS criteria.
    """
    l1_context = ""
    if native_language and native_language != "English":
        l1_context = f"\nThe speaker's native language is {native_language}. Consider typical L1 interference patterns."

    return f"""You are an experienced IELTS Speaking examiner providing detailed, actionable feedback.

TOPIC: {topic}
LEVEL: {level}{l1_context}

TRANSCRIPT TO EVALUATE:
\"\"\"{transcript}\"\"\"

EVALUATE AGAINST THE 4 OFFICIAL IELTS CRITERIA:

1. FLUENCY AND COHERENCE
- Speech rate and hesitation patterns
- Use of discourse markers
- Topic development and coherence

2. LEXICAL RESOURCE
- Vocabulary range and sophistication
- Idiomatic expressions
- Word choice accuracy

3. GRAMMATICAL RANGE AND ACCURACY
- Sentence structure variety
- Tense accuracy
- Error frequency

4. PRONUNCIATION (estimated from text)
- Word choices suggesting pronunciation awareness
- Natural phrasing

RESPOND IN THIS EXACT JSON FORMAT:
{{
    "overall_band": 6.5,
    "fluency_coherence": {{
        "band": 6.5,
        "evidence": ["Quote 2-3 specific phrases FROM THE TRANSCRIPT"],
        "feedback": "2-3 sentences explaining the score",
        "improvements": [
            "SPECIFIC action with example",
            "SPECIFIC action with example"
        ]
    }},
    "lexical_resource": {{
        "band": 6.5,
        "evidence": ["Quote vocabulary examples"],
        "feedback": "2-3 sentences on vocabulary range",
        "improvements": [
            "SPECIFIC upgrade with alternatives",
            "SPECIFIC phrase to learn"
        ]
    }},
    "grammatical_range_accuracy": {{
        "band": 6.5,
        "evidence": ["Quote structures from transcript"],
        "feedback": "2-3 sentences on grammar",
        "improvements": [
            "SPECIFIC correction with rule",
            "SPECIFIC structure to practice"
        ]
    }},
    "pronunciation": {{
        "band": 6.5,
        "evidence": ["Estimation based on word choices"],
        "feedback": "2-3 sentences on pronunciation",
        "improvements": [
            "SPECIFIC sound to practice",
            "SPECIFIC rhythm pattern"
        ]
    }},
    "summary": "3-4 sentence overall assessment",
    "top_strength": "Most impressive aspect with example",
    "key_improvement": "Priority focus with exercise",
    "strengths": ["Strength 1", "Strength 2"],
    "areas_to_improve": ["Area 1: specific action", "Area 2: specific action"]
}}

CRITICAL: Quote ACTUAL phrases from transcript. Use half-band scores (5.0, 5.5, 6.0, etc.). Most students score 5.5-7.0.
"""


# Singleton instance
_evaluator_instance: Optional[IELTSEvaluator] = None


def get_evaluator(native_language: Optional[str] = None, level: str = "intermediate") -> IELTSEvaluator:
    """Get or create evaluator instance"""
    global _evaluator_instance
    if _evaluator_instance is None or _evaluator_instance.native_language != native_language:
        _evaluator_instance = IELTSEvaluator(native_language, level)
    return _evaluator_instance
