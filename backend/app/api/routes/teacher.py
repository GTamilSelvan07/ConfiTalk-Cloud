"""
Teacher API Routes
Class management, curriculum creation, student progress monitoring
"""
import logging
from typing import List
from fastapi import APIRouter, HTTPException, Depends, status

from app.api.deps import get_current_user, require_teacher, ClerkUser, get_db, get_admin_db
from app.models.schemas import (
    ClassCreate, ClassResponse, AddStudentRequest,
    CurriculumCreate, CurriculumResponse, AssignCurriculumRequest,
    LessonCreate
)

logger = logging.getLogger(__name__)

router = APIRouter()


# ============================================
# Class Management
# ============================================

@router.get("/dashboard")
async def get_teacher_dashboard(user: ClerkUser = Depends(require_teacher)):
    """
    Get teacher dashboard statistics.

    Returns:
        Dashboard with class count, student count, recent activity
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        teacher_id = db_user.data[0]["id"]

        # Get class count
        classes = db.table("classes").select("id").eq("teacher_id", teacher_id).execute()
        class_count = len(classes.data) if classes.data else 0

        # Get total student count across all classes
        student_count = 0
        if classes.data:
            class_ids = [c["id"] for c in classes.data]
            enrollments = db.table("class_enrollments")\
                .select("id")\
                .in_("class_id", class_ids)\
                .eq("status", "active")\
                .execute()
            student_count = len(enrollments.data) if enrollments.data else 0

        # Get recent sessions from classes
        recent_sessions = []
        if classes.data:
            sessions = db.table("sessions")\
                .select("*, user_id(full_name, email)")\
                .in_("class_id", class_ids)\
                .order("started_at", desc=True)\
                .limit(10)\
                .execute()
            recent_sessions = sessions.data if sessions.data else []

        return {
            "class_count": class_count,
            "student_count": student_count,
            "recent_sessions": recent_sessions
        }

    except Exception as e:
        logger.error(f"Failed to get teacher dashboard: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get dashboard: {str(e)}"
        )


@router.get("/classes", response_model=List[ClassResponse])
async def get_classes(user: ClerkUser = Depends(require_teacher)):
    """
    Get all classes for teacher.

    Returns:
        List of classes
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        teacher_id = db_user.data[0]["id"]

        # Get classes
        classes = db.table("classes").select("*").eq("teacher_id", teacher_id).execute()

        # Get student counts for each class
        result = []
        for cls in (classes.data or []):
            enrollments = db.table("class_enrollments")\
                .select("id")\
                .eq("class_id", cls["id"])\
                .eq("status", "active")\
                .execute()

            cls["student_count"] = len(enrollments.data) if enrollments.data else 0
            result.append(cls)

        return result

    except Exception as e:
        logger.error(f"Failed to get classes: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get classes: {str(e)}"
        )


@router.post("/classes", response_model=ClassResponse)
async def create_class(
    class_data: ClassCreate,
    user: ClerkUser = Depends(require_teacher)
):
    """
    Create a new class.

    Args:
        class_data: Class creation data
        user: Current teacher

    Returns:
        Created class
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id, organization_id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        teacher_id = db_user.data[0]["id"]
        organization_id = db_user.data[0].get("organization_id")

        # Create class
        new_class = db.table("classes").insert({
            "teacher_id": teacher_id,
            "organization_id": organization_id,
            "name": class_data.name,
            "description": class_data.description,
            "settings": class_data.settings or {}
        }).execute()

        logger.info(f"Created class {new_class.data[0]['id']} for teacher {teacher_id}")

        result = new_class.data[0]
        result["student_count"] = 0

        return result

    except Exception as e:
        logger.error(f"Failed to create class: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create class: {str(e)}"
        )


@router.get("/classes/{class_id}")
async def get_class(
    class_id: str,
    user: ClerkUser = Depends(require_teacher)
):
    """
    Get class details with student list.

    Args:
        class_id: Class ID
        user: Current teacher

    Returns:
        Class details with enrolled students
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        teacher_id = db_user.data[0]["id"]

        # Get class (verify ownership)
        cls = db.table("classes").select("*").eq("id", class_id).eq("teacher_id", teacher_id).execute()

        if not cls.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")

        # Get enrolled students
        enrollments = db.table("class_enrollments")\
            .select("*, student_id(id, email, full_name, avatar_url)")\
            .eq("class_id", class_id)\
            .eq("status", "active")\
            .execute()

        students = [e["student_id"] for e in enrollments.data] if enrollments.data else []

        return {
            "class": cls.data[0],
            "students": students
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get class: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get class: {str(e)}"
        )


@router.put("/classes/{class_id}")
async def update_class(
    class_id: str,
    class_data: ClassCreate,
    user: ClerkUser = Depends(require_teacher)
):
    """
    Update class details.

    Args:
        class_id: Class ID
        class_data: Updated class data
        user: Current teacher

    Returns:
        Updated class
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        teacher_id = db_user.data[0]["id"]

        # Update class (verify ownership)
        updated = db.table("classes").update({
            "name": class_data.name,
            "description": class_data.description,
            "settings": class_data.settings or {}
        }).eq("id", class_id).eq("teacher_id", teacher_id).execute()

        if not updated.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")

        logger.info(f"Updated class {class_id}")

        return updated.data[0]

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update class: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update class: {str(e)}"
        )


@router.delete("/classes/{class_id}")
async def delete_class(
    class_id: str,
    user: ClerkUser = Depends(require_teacher)
):
    """
    Delete a class.

    Args:
        class_id: Class ID
        user: Current teacher

    Returns:
        Success message
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        teacher_id = db_user.data[0]["id"]

        # Delete class (cascade will handle enrollments)
        deleted = db.table("classes").delete().eq("id", class_id).eq("teacher_id", teacher_id).execute()

        if not deleted.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")

        logger.info(f"Deleted class {class_id}")

        return {"success": True, "message": "Class deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete class: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete class: {str(e)}"
        )


@router.post("/classes/{class_id}/students")
async def add_student_to_class(
    class_id: str,
    request: AddStudentRequest,
    user: ClerkUser = Depends(require_teacher)
):
    """
    Add student to class by email.

    Args:
        class_id: Class ID
        request: Student email
        user: Current teacher

    Returns:
        Success message
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        teacher_id = db_user.data[0]["id"]

        # Verify class ownership
        cls = db.table("classes").select("id").eq("id", class_id).eq("teacher_id", teacher_id).execute()
        if not cls.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")

        # Find student by email
        student = db.table("users").select("id").eq("email", request.student_email).eq("role", "student").execute()
        if not student.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

        student_id = student.data[0]["id"]

        # Add enrollment
        db.table("class_enrollments").insert({
            "class_id": class_id,
            "student_id": student_id,
            "status": "active"
        }).execute()

        logger.info(f"Added student {student_id} to class {class_id}")

        return {"success": True, "message": "Student added to class"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to add student: {e}")
        # Check for duplicate enrollment
        if "duplicate key" in str(e).lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student is already enrolled in this class"
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add student: {str(e)}"
        )


@router.delete("/classes/{class_id}/students/{student_id}")
async def remove_student_from_class(
    class_id: str,
    student_id: str,
    user: ClerkUser = Depends(require_teacher)
):
    """
    Remove student from class.

    Args:
        class_id: Class ID
        student_id: Student ID
        user: Current teacher

    Returns:
        Success message
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        teacher_id = db_user.data[0]["id"]

        # Verify class ownership
        cls = db.table("classes").select("id").eq("id", class_id).eq("teacher_id", teacher_id).execute()
        if not cls.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")

        # Remove enrollment
        db.table("class_enrollments").delete().eq("class_id", class_id).eq("student_id", student_id).execute()

        logger.info(f"Removed student {student_id} from class {class_id}")

        return {"success": True, "message": "Student removed from class"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to remove student: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to remove student: {str(e)}"
        )


# ============================================
# Curriculum Management
# ============================================

@router.get("/curricula", response_model=List[CurriculumResponse])
async def get_curricula(user: ClerkUser = Depends(require_teacher)):
    """
    Get all curricula created by teacher.

    Returns:
        List of curricula
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        teacher_id = db_user.data[0]["id"]

        # Get curricula
        curricula = db.table("curricula").select("*").eq("creator_id", teacher_id).execute()

        # Get lesson counts
        result = []
        for curr in (curricula.data or []):
            lessons = db.table("curriculum_lessons").select("id").eq("curriculum_id", curr["id"]).execute()
            curr["lesson_count"] = len(lessons.data) if lessons.data else 0
            result.append(curr)

        return result

    except Exception as e:
        logger.error(f"Failed to get curricula: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get curricula: {str(e)}"
        )


@router.post("/curricula", response_model=CurriculumResponse)
async def create_curriculum(
    curriculum_data: CurriculumCreate,
    user: ClerkUser = Depends(require_teacher)
):
    """
    Create a new curriculum.

    Args:
        curriculum_data: Curriculum data with lessons
        user: Current teacher

    Returns:
        Created curriculum
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id, organization_id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        teacher_id = db_user.data[0]["id"]
        organization_id = db_user.data[0].get("organization_id")

        # Create curriculum
        curriculum = db.table("curricula").insert({
            "creator_id": teacher_id,
            "organization_id": organization_id,
            "title": curriculum_data.title,
            "description": curriculum_data.description,
            "is_public": curriculum_data.is_public
        }).execute()

        curriculum_id = curriculum.data[0]["id"]

        # Add lessons
        if curriculum_data.lessons:
            lessons = [
                {
                    "curriculum_id": curriculum_id,
                    "order_index": idx,
                    "title": lesson.title,
                    "topic": lesson.topic,
                    "ielts_part": lesson.ielts_part,
                    "description": lesson.description,
                    "instructions": lesson.instructions,
                    "duration_minutes": lesson.duration_minutes,
                    "resources": lesson.resources or []
                }
                for idx, lesson in enumerate(curriculum_data.lessons)
            ]
            db.table("curriculum_lessons").insert(lessons).execute()

        logger.info(f"Created curriculum {curriculum_id} with {len(curriculum_data.lessons)} lessons")

        result = curriculum.data[0]
        result["lesson_count"] = len(curriculum_data.lessons)

        return result

    except Exception as e:
        logger.error(f"Failed to create curriculum: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create curriculum: {str(e)}"
        )


@router.get("/curricula/{curriculum_id}")
async def get_curriculum(
    curriculum_id: str,
    user: ClerkUser = Depends(require_teacher)
):
    """
    Get curriculum details with lessons.

    Args:
        curriculum_id: Curriculum ID
        user: Current teacher

    Returns:
        Curriculum with lessons
    """
    db = get_db()

    try:
        # Get curriculum
        curriculum = db.table("curricula").select("*").eq("id", curriculum_id).execute()

        if not curriculum.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Curriculum not found")

        # Get lessons
        lessons = db.table("curriculum_lessons")\
            .select("*")\
            .eq("curriculum_id", curriculum_id)\
            .order("order_index")\
            .execute()

        return {
            "curriculum": curriculum.data[0],
            "lessons": lessons.data if lessons.data else []
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get curriculum: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get curriculum: {str(e)}"
        )


@router.post("/curricula/{curriculum_id}/assign")
async def assign_curriculum(
    curriculum_id: str,
    request: AssignCurriculumRequest,
    user: ClerkUser = Depends(require_teacher)
):
    """
    Assign curriculum to a class.

    Args:
        curriculum_id: Curriculum ID
        request: Assignment details (class_id, due_date)
        user: Current teacher

    Returns:
        Success message
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        teacher_id = db_user.data[0]["id"]

        # Verify class ownership
        cls = db.table("classes").select("id").eq("id", request.class_id).eq("teacher_id", teacher_id).execute()
        if not cls.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")

        # Assign curriculum
        db.table("curriculum_assignments").insert({
            "curriculum_id": curriculum_id,
            "class_id": request.class_id,
            "assigned_by": teacher_id,
            "due_date": request.due_date.isoformat() if request.due_date else None
        }).execute()

        logger.info(f"Assigned curriculum {curriculum_id} to class {request.class_id}")

        return {"success": True, "message": "Curriculum assigned to class"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to assign curriculum: {e}")
        if "duplicate key" in str(e).lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Curriculum already assigned to this class"
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to assign curriculum: {str(e)}"
        )


# ============================================
# Student Progress Monitoring
# ============================================

@router.get("/students/{student_id}")
async def get_student_progress(
    student_id: str,
    user: ClerkUser = Depends(require_teacher)
):
    """
    Get detailed progress for a specific student.
    Teacher can only view students in their classes.

    Args:
        student_id: Student ID
        user: Current teacher

    Returns:
        Student progress data
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        teacher_id = db_user.data[0]["id"]

        # Verify student is in teacher's class
        enrollments = db.table("class_enrollments")\
            .select("class_id")\
            .eq("student_id", student_id)\
            .in_("class_id", db.table("classes").select("id").eq("teacher_id", teacher_id))\
            .execute()

        if not enrollments.data:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Student not in your classes"
            )

        # Get student progress
        progress = db.table("user_progress").select("*").eq("user_id", student_id).execute()

        # Get recent sessions
        sessions = db.table("sessions")\
            .select("*")\
            .eq("user_id", student_id)\
            .order("started_at", desc=True)\
            .limit(10)\
            .execute()

        return {
            "progress": progress.data[0] if progress.data else None,
            "recent_sessions": sessions.data if sessions.data else []
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get student progress: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get student progress: {str(e)}"
        )


@router.get("/classes/{class_id}/analytics")
async def get_class_analytics(
    class_id: str,
    user: ClerkUser = Depends(require_teacher)
):
    """
    Get analytics for a class.

    Args:
        class_id: Class ID
        user: Current teacher

    Returns:
        Class analytics (avg band scores, engagement, etc.)
    """
    db = get_db()

    try:
        # Get user ID
        db_user = db.table("users").select("id").eq("clerk_id", user.clerk_id).execute()
        if not db_user.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        teacher_id = db_user.data[0]["id"]

        # Verify class ownership
        cls = db.table("classes").select("id").eq("id", class_id).eq("teacher_id", teacher_id).execute()
        if not cls.data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")

        # Get all sessions for this class
        sessions = db.table("sessions").select("*").eq("class_id", class_id).eq("status", "completed").execute()

        if not sessions.data:
            return {
                "total_sessions": 0,
                "avg_band": None,
                "engagement": {}
            }

        # Calculate analytics
        total_sessions = len(sessions.data)
        band_scores = [s["overall_band"] for s in sessions.data if s.get("overall_band")]
        avg_band = sum(band_scores) / len(band_scores) if band_scores else None

        # Student engagement (sessions per student)
        student_sessions = {}
        for s in sessions.data:
            student_id = s["user_id"]
            student_sessions[student_id] = student_sessions.get(student_id, 0) + 1

        return {
            "total_sessions": total_sessions,
            "avg_band": avg_band,
            "engagement": student_sessions,
            "recent_sessions": sessions.data[:10] if sessions.data else []
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get class analytics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get class analytics: {str(e)}"
        )
