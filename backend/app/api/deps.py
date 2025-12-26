"""
API Dependencies
Common dependencies for API routes (auth, database, etc.)
"""
from fastapi import Depends
from app.core.security import (
    get_current_user,
    require_student,
    require_teacher,
    require_admin,
    ClerkUser
)
from app.core.database import get_db, get_admin_db
from app.services.stt import get_stt, DeepgramSTT
from app.services.tts import get_tts, AzureTTS
from app.services.llm import get_llm, GeminiLLM
from app.services.ielts import get_evaluator, IELTSEvaluator
from app.services.storage import get_storage, R2Storage

# Re-export for convenience
__all__ = [
    "get_current_user",
    "require_student",
    "require_teacher",
    "require_admin",
    "ClerkUser",
    "get_db",
    "get_admin_db",
    "get_stt",
    "get_tts",
    "get_llm",
    "get_evaluator",
    "get_storage",
    "DeepgramSTT",
    "AzureTTS",
    "GeminiLLM",
    "IELTSEvaluator",
    "R2Storage",
]
