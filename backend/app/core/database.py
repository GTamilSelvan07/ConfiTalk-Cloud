"""
Database Module
Supabase PostgreSQL client with connection pooling
"""
import logging
from typing import Optional
from supabase import create_client, Client
from postgrest.exceptions import APIError

from app.core.config import settings

logger = logging.getLogger(__name__)

# Global Supabase client instances
_supabase_client: Optional[Client] = None
_supabase_admin_client: Optional[Client] = None


async def init_db():
    """Initialize database connections"""
    global _supabase_client, _supabase_admin_client

    # Skip database init if using placeholder credentials (for local testing)
    if "your" in settings.SUPABASE_URL.lower() or "your" in settings.SUPABASE_ANON_KEY.lower():
        logger.warning("Supabase credentials not configured - database features disabled")
        logger.warning("Add real Supabase credentials to .env for database functionality")
        return

    try:
        # Public client (with RLS)
        _supabase_client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_ANON_KEY
        )

        # Admin client (bypasses RLS)
        _supabase_admin_client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_SERVICE_ROLE_KEY
        )

        logger.info("Supabase clients initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize Supabase clients: {e}")
        if settings.ENVIRONMENT == "production":
            raise
        logger.warning("Continuing without database connection (development mode)")


def get_db() -> Client:
    """
    Get Supabase client (with RLS).

    Usage:
        db = get_db()
        result = db.table("sessions").select("*").eq("user_id", user_id).execute()
    """
    if _supabase_client is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return _supabase_client


def get_admin_db() -> Client:
    """
    Get Supabase admin client (bypasses RLS).
    Use with caution - only for admin operations.
    """
    if _supabase_admin_client is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return _supabase_admin_client


async def close_db():
    """Close database connections"""
    global _supabase_client, _supabase_admin_client

    # Supabase client doesn't need explicit closing
    _supabase_client = None
    _supabase_admin_client = None

    logger.info("Database connections closed")


class DatabaseHelper:
    """Helper class for common database operations"""

    @staticmethod
    def handle_db_error(e: Exception, operation: str = "Database operation"):
        """Handle database errors and return user-friendly message"""
        if isinstance(e, APIError):
            logger.error(f"{operation} failed: {e.message}")
            if "duplicate key" in str(e.message).lower():
                return "Record already exists"
            elif "foreign key" in str(e.message).lower():
                return "Referenced record not found"
            elif "violates row-level security" in str(e.message).lower():
                return "Access denied"
            else:
                return f"Database error: {e.message}"
        else:
            logger.error(f"{operation} failed: {str(e)}")
            return f"Operation failed: {str(e)}"

    @staticmethod
    async def get_user_by_clerk_id(clerk_id: str) -> Optional[dict]:
        """Get user by Clerk ID"""
        db = get_db()
        try:
            result = db.table("users").select("*").eq("clerk_id", clerk_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"Failed to get user by clerk_id: {e}")
            return None

    @staticmethod
    async def create_or_update_user(clerk_id: str, email: str, full_name: Optional[str] = None,
                                   avatar_url: Optional[str] = None, role: str = "student") -> dict:
        """Create or update user from Clerk webhook"""
        db = get_admin_db()
        try:
            # Check if user exists
            existing = await DatabaseHelper.get_user_by_clerk_id(clerk_id)

            user_data = {
                "clerk_id": clerk_id,
                "email": email,
                "full_name": full_name,
                "avatar_url": avatar_url,
                "role": role,
            }

            if existing:
                # Update existing user
                result = db.table("users").update(user_data).eq("clerk_id", clerk_id).execute()
                logger.info(f"Updated user: {clerk_id}")
            else:
                # Create new user
                result = db.table("users").insert(user_data).execute()
                logger.info(f"Created new user: {clerk_id}")

            return result.data[0]
        except Exception as e:
            logger.error(f"Failed to create/update user: {e}")
            raise
