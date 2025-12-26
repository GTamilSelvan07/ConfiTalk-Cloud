"""
Student API Routes
Dashboard, progress tracking, sessions, assignments
"""
import logging
from typing import List
from fastapi import APIRouter, HTTPException, Depends, status
from datetime import datetime, timedelta

from app.api.deps import get_current_user, require_student, ClerkUser, get_db
from app.models.schemas import (
    DashboardStats, ProgressResponse, SessionResponse,
    UserProfile, UserPreferences
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard(user: ClerkUser = Depends(require_student)):
    """
    Get student dashboard statistics.

    Returns:
        Dashboard stats including sessions, streak, band scores, recent sessions
    """
    db = get_db()

    try:
        # Get user from database
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        user_id = db_user.data[0]["id"]

        # Get progress data
        progress = db.table("user_progress").select("*").eq("user_id", user_id).execute()

        if progress.data:
            progress_data = progress.data[0]
            total_sessions = progress_data.get("total_sessions", 0)
            total_minutes = progress_data.get("total_practice_minutes", 0)
            current_streak = progress_data.get("current_streak_days", 0)
            avg_band = progress_data.get("avg_overall_band")
        else:
            total_sessions = 0
            total_minutes = 0
            current_streak = 0
            avg_band = None

        # Get recent sessions (last 5)
        recent_sessions = db.table("sessions").select("*")\
            .eq("user_id", user_id)\
            .order("started_at", desc=True)\
            .limit(5)\
            .execute()

        # Get upcoming assignments
        assignments = db.table("curriculum_assignments")\
            .select("*, curriculum_id(title), class_id(name)")\
            .eq("class_id.class_enrollments.student_id", user_id)\
            .gte("due_date", datetime.utcnow().isoformat())\
            .order("due_date")\
            .limit(5)\
            .execute()

        return DashboardStats(
            total_sessions=total_sessions,
            total_practice_minutes=total_minutes,
            current_streak_days=current_streak,
            avg_overall_band=avg_band,
            recent_sessions=recent_sessions.data if recent_sessions.data else [],
            upcoming_assignments=assignments.data if assignments.data else []
        )

    except Exception as e:
        logger.error(f"Failed to get dashboard: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get dashboard: {str(e)}"
        )


@router.get("/progress", response_model=ProgressResponse)
async def get_progress(user: ClerkUser = Depends(require_student)):
    """
    Get detailed progress tracking.

    Returns:
        Progress data including band history, topic history, streaks
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        user_id = db_user.data[0]["id"]

        # Get progress
        progress = db.table("user_progress").select("*").eq("user_id", user_id).execute()

        if not progress.data:
            # Create initial progress record
            progress = db.table("user_progress").insert({
                "user_id": user_id,
                "total_sessions": 0,
                "total_practice_minutes": 0,
                "current_streak_days": 0,
                "longest_streak_days": 0
            }).execute()

        progress_data = progress.data[0]

        return ProgressResponse(
            total_sessions=progress_data.get("total_sessions", 0),
            total_practice_minutes=progress_data.get("total_practice_minutes", 0),
            current_streak_days=progress_data.get("current_streak_days", 0),
            longest_streak_days=progress_data.get("longest_streak_days", 0),
            avg_overall_band=progress_data.get("avg_overall_band"),
            avg_fluency_band=progress_data.get("avg_fluency_band"),
            avg_lexical_band=progress_data.get("avg_lexical_band"),
            avg_grammar_band=progress_data.get("avg_grammar_band"),
            avg_pronunciation_band=progress_data.get("avg_pronunciation_band"),
            band_history=progress_data.get("band_history", []),
            topic_history=progress_data.get("topic_history", [])
        )

    except Exception as e:
        logger.error(f"Failed to get progress: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get progress: {str(e)}"
        )


@router.get("/sessions", response_model=List[SessionResponse])
async def get_session_history(
    limit: int = 20,
    offset: int = 0,
    user: ClerkUser = Depends(require_student)
):
    """
    Get session history for student.

    Args:
        limit: Number of sessions to return (default: 20)
        offset: Offset for pagination (default: 0)
        user: Current user

    Returns:
        List of sessions
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        user_id = db_user.data[0]["id"]

        # Get sessions
        sessions = db.table("sessions").select("*")\
            .eq("user_id", user_id)\
            .order("started_at", desc=True)\
            .range(offset, offset + limit - 1)\
            .execute()

        return sessions.data if sessions.data else []

    except Exception as e:
        logger.error(f"Failed to get sessions: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get sessions: {str(e)}"
        )


@router.get("/classes")
async def get_enrolled_classes(user: ClerkUser = Depends(require_student)):
    """
    Get classes student is enrolled in.

    Returns:
        List of enrolled classes
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        user_id = db_user.data[0]["id"]

        # Get enrolled classes
        enrollments = db.table("class_enrollments")\
            .select("*, class_id(*)")\
            .eq("student_id", user_id)\
            .eq("status", "active")\
            .execute()

        classes = [e["class_id"] for e in enrollments.data] if enrollments.data else []

        return {"classes": classes}

    except Exception as e:
        logger.error(f"Failed to get classes: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get classes: {str(e)}"
        )


@router.get("/assignments")
async def get_assignments(user: ClerkUser = Depends(require_student)):
    """
    Get assigned curricula for student.

    Returns:
        List of assigned curricula with due dates
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        user_id = db_user.data[0]["id"]

        # Get assignments through class enrollments
        assignments = db.table("curriculum_assignments")\
            .select("*, curriculum_id(title, description), class_id(name)")\
            .in_("class_id", db.table("class_enrollments").select("class_id").eq("student_id", user_id))\
            .order("due_date")\
            .execute()

        return {"assignments": assignments.data if assignments.data else []}

    except Exception as e:
        logger.error(f"Failed to get assignments: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get assignments: {str(e)}"
        )


@router.get("/profile", response_model=UserProfile)
async def get_profile(user: ClerkUser = Depends(require_student)):
    """
    Get student profile.

    Returns:
        User profile with preferences
    """
    db = get_db()

    try:
        # Get full user profile
        db_user = db.table("users").select("*").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        return db_user.data[0]

    except Exception as e:
        logger.error(f"Failed to get profile: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get profile: {str(e)}"
        )


@router.put("/preferences")
async def update_preferences(
    preferences: UserPreferences,
    user: ClerkUser = Depends(require_student)
):
    """
    Update student preferences (native language, level, region, etc.).

    Args:
        preferences: User preferences
        user: Current user

    Returns:
        Success message
    """
    db = get_db()

    try:
        # Update user preferences
        updated = db.table("users").update({
            "native_language": preferences.native_language,
            "proficiency_level": preferences.proficiency_level,
            "cultural_region": preferences.cultural_region,
            "coach_style": preferences.coach_style
        }).eq("clerk_id", user.clerk_id).execute()

        if not updated.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        logger.info(f"Updated preferences for user {user.clerk_id}")

        return {"success": True, "message": "Preferences updated successfully"}

    except Exception as e:
        logger.error(f"Failed to update preferences: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update preferences: {str(e)}"
        )
