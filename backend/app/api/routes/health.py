"""
Health Check Endpoint
Service health and dependency checks
"""
from fastapi import APIRouter
from app.core.config import settings
from app.core.database import get_db

router = APIRouter()


@router.get("/health")
async def health_check():
    """
    Health check endpoint.
    Returns service status and version.
    """
    # Test database connection
    db_status = "ok"
    try:
        db = get_db()
        # Simple query to test connection
        db.table("users").select("id").limit(1).execute()
    except Exception as e:
        db_status = f"error: {str(e)}"

    return {
        "service": "ConfiTalk Cloud API",
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "database": db_status,
        "version": "1.0.0"
    }


@router.get("/health/ready")
async def readiness_check():
    """
    Readiness check for Kubernetes/container orchestration.
    Returns 200 if service is ready to accept traffic.
    """
    try:
        # Check critical dependencies
        db = get_db()
        db.table("users").select("id").limit(1).execute()

        return {"ready": True}
    except Exception as e:
        return {"ready": False, "error": str(e)}, 503


@router.get("/health/live")
async def liveness_check():
    """
    Liveness check for Kubernetes/container orchestration.
    Returns 200 if service is alive (even if not ready).
    """
    return {"alive": True}
