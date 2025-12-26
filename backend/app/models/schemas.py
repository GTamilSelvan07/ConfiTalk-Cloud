"""
Pydantic Schemas
Request and response models for API endpoints
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, EmailStr


# ============================================
# User & Authentication
# ============================================

class UserPreferences(BaseModel):
    """User preferences for personalized coaching"""
    native_language: str = Field(..., description="Native language code (e.g., 'zh', 'ja', 'es')")
    proficiency_level: str = Field(..., description="Proficiency level: beginner, intermediate, advanced")
    cultural_region: str = Field(..., description="Cultural region: east_asian, south_asian, etc.")
    coach_style: Optional[str] = Field(None, description="Coaching style preference")


class UserProfile(BaseModel):
    """User profile response"""
    id: str
    clerk_id: str
    email: str
    full_name: Optional[str]
    avatar_url: Optional[str]
    role: str
    organization_id: Optional[str]
    native_language: Optional[str]
    proficiency_level: Optional[str]
    cultural_region: Optional[str]
    coach_style: Optional[str]
    created_at: datetime
    last_active_at: Optional[datetime]


# ============================================
# Session Management
# ============================================

class SessionCreate(BaseModel):
    """Create new session request"""
    topic: str = Field(..., description="IELTS speaking topic")
    ielts_part: Optional[int] = Field(None, description="IELTS part (1, 2, or 3)")
    class_id: Optional[str] = Field(None, description="Class ID if part of class assignment")
    lesson_id: Optional[str] = Field(None, description="Lesson ID if following curriculum")


class SessionResponse(BaseModel):
    """Session response"""
    id: str
    user_id: str
    topic: str
    ielts_part: Optional[int]
    status: str  # in_progress, completed, abandoned
    started_at: datetime
    completed_at: Optional[datetime]
    duration_seconds: Optional[int]
    word_count: Optional[int]
    overall_band: Optional[float]
    transcript: Optional[str]
    audio_url: Optional[str]
    report_url: Optional[str]


class TranscribeRequest(BaseModel):
    """Speech-to-text request"""
    audio: bytes = Field(..., description="Audio file bytes")
    language: Optional[str] = Field(None, description="Language code for transcription")


class TranscribeResponse(BaseModel):
    """Speech-to-text response"""
    text: str
    language: str
    confidence: float
    duration: float
    words: Optional[List[Dict[str, Any]]] = None


class SynthesizeRequest(BaseModel):
    """Text-to-speech request"""
    text: str = Field(..., description="Text to synthesize")
    voice: Optional[str] = Field(None, description="Voice name (optional)")
    native_language: Optional[str] = Field(None, description="Native language for bilingual synthesis")
    rate: str = Field("+0%", description="Speech rate modifier")


class BrainstormRequest(BaseModel):
    """Brainstorm request"""
    topic: str
    thoughts: str = Field(..., description="Student's initial thoughts")
    level: str = Field("intermediate", description="Proficiency level")
    native_language: Optional[str] = None
    region: Optional[str] = None


class PhrasesRequest(BaseModel):
    """Get useful phrases request"""
    topic: str
    input_text: Optional[str] = Field(None, description="Student's brainstorm input")
    level: str = Field("intermediate")
    native_language: Optional[str] = None
    region: Optional[str] = None


class FeedbackRequest(BaseModel):
    """Get feedback request"""
    response: str = Field(..., description="Student's speaking response transcript")
    level: str = Field("intermediate")
    native_language: Optional[str] = None
    region: Optional[str] = None


class EvaluateRequest(BaseModel):
    """IELTS evaluation request"""
    transcript: str = Field(..., description="Speaking transcript")
    topic: str = Field(..., description="IELTS topic")
    duration_seconds: int = Field(..., description="Response duration in seconds")
    level: str = Field("intermediate")
    native_language: Optional[str] = None


class CriterionScore(BaseModel):
    """Score for single IELTS criterion"""
    criterion: str
    band: float
    descriptor: str
    evidence: List[str]
    improvements: List[str]


class EvaluationResponse(BaseModel):
    """IELTS evaluation response"""
    overall_band: float
    fluency_coherence: CriterionScore
    lexical_resource: CriterionScore
    grammatical_range_accuracy: CriterionScore
    pronunciation: CriterionScore
    summary: str
    strengths: List[str]
    areas_to_improve: List[str]


# ============================================
# Student Dashboard
# ============================================

class DashboardStats(BaseModel):
    """Student dashboard statistics"""
    total_sessions: int
    total_practice_minutes: int
    current_streak_days: int
    avg_overall_band: Optional[float]
    recent_sessions: List[SessionResponse]
    upcoming_assignments: Optional[List[Dict[str, Any]]]


class ProgressResponse(BaseModel):
    """Student progress response"""
    total_sessions: int
    total_practice_minutes: int
    current_streak_days: int
    longest_streak_days: int
    avg_overall_band: Optional[float]
    avg_fluency_band: Optional[float]
    avg_lexical_band: Optional[float]
    avg_grammar_band: Optional[float]
    avg_pronunciation_band: Optional[float]
    band_history: List[Dict[str, Any]]
    topic_history: List[Dict[str, Any]]


# ============================================
# Teacher - Classes
# ============================================

class ClassCreate(BaseModel):
    """Create class request"""
    name: str = Field(..., description="Class name")
    description: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None


class ClassResponse(BaseModel):
    """Class response"""
    id: str
    teacher_id: str
    name: str
    description: Optional[str]
    created_at: datetime
    student_count: Optional[int] = 0


class AddStudentRequest(BaseModel):
    """Add student to class request"""
    student_email: str = Field(..., description="Student email address")


# ============================================
# Teacher - Curriculum
# ============================================

class LessonCreate(BaseModel):
    """Create lesson request"""
    title: str
    topic: str
    ielts_part: int
    description: Optional[str] = None
    instructions: Optional[str] = None
    duration_minutes: int = Field(10, description="Lesson duration in minutes")
    resources: Optional[List[Dict[str, str]]] = None


class CurriculumCreate(BaseModel):
    """Create curriculum request"""
    title: str = Field(..., description="Curriculum title")
    description: Optional[str] = None
    is_public: bool = Field(False, description="Make curriculum public")
    lessons: List[LessonCreate] = Field([], description="Initial lessons")


class CurriculumResponse(BaseModel):
    """Curriculum response"""
    id: str
    creator_id: str
    title: str
    description: Optional[str]
    is_public: bool
    lesson_count: int
    created_at: datetime


class AssignCurriculumRequest(BaseModel):
    """Assign curriculum to class request"""
    class_id: str
    due_date: Optional[datetime] = None


# ============================================
# Webhooks
# ============================================

class ClerkWebhookEvent(BaseModel):
    """Clerk webhook event"""
    type: str = Field(..., description="Event type (user.created, user.updated, etc.)")
    data: Dict[str, Any] = Field(..., description="Event data")


# ============================================
# Common Responses
# ============================================

class SuccessResponse(BaseModel):
    """Generic success response"""
    success: bool = True
    message: str


class ErrorResponse(BaseModel):
    """Error response"""
    success: bool = False
    error: str
    detail: Optional[str] = None
