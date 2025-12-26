"""
Security Module
Clerk JWT verification and role-based access control
"""
import logging
from typing import Optional
from fastapi import HTTPException, Security, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)

# Security scheme
security = HTTPBearer()


class ClerkUser:
    """Represents an authenticated Clerk user"""

    def __init__(self, user_id: str, email: Optional[str] = None, role: Optional[str] = None):
        self.user_id = user_id
        self.clerk_id = user_id  # Alias for compatibility
        self.email = email
        self.role = role or "student"  # Default role

    def is_student(self) -> bool:
        return self.role == "student"

    def is_teacher(self) -> bool:
        return self.role in ["teacher", "admin"]

    def is_admin(self) -> bool:
        return self.role == "admin"


async def get_clerk_public_key() -> dict:
    """
    Fetch Clerk's public JWKS for JWT verification.
    Cached for performance.
    """
    # TODO: Implement caching with TTL
    clerk_domain = settings.CLERK_PUBLISHABLE_KEY.split("_")[1]  # Extract from pk_test_xxx or pk_live_xxx
    jwks_url = f"https://{clerk_domain}.clerk.accounts.dev/.well-known/jwks.json"

    async with httpx.AsyncClient() as client:
        response = await client.get(jwks_url)
        response.raise_for_status()
        return response.json()


async def verify_clerk_token(token: str) -> ClerkUser:
    """
    Verify Clerk JWT token and extract user information.

    Args:
        token: JWT token from Authorization header

    Returns:
        ClerkUser object with user_id, email, role

    Raises:
        HTTPException: If token is invalid
    """
    try:
        # Decode without verification first to get header
        unverified_header = jwt.get_unverified_header(token)

        # Get JWKS from Clerk
        jwks = await get_clerk_public_key()

        # Find matching key
        rsa_key = {}
        for key in jwks["keys"]:
            if key["kid"] == unverified_header["kid"]:
                rsa_key = {
                    "kty": key["kty"],
                    "kid": key["kid"],
                    "use": key["use"],
                    "n": key["n"],
                    "e": key["e"]
                }
                break

        if not rsa_key:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Unable to find appropriate key"
            )

        # Verify and decode token
        payload = jwt.decode(
            token,
            rsa_key,
            algorithms=["RS256"],
            options={"verify_aud": False}  # Clerk doesn't use standard aud claim
        )

        # Extract user information
        user_id = payload.get("sub")
        email = payload.get("email")

        # Get role from metadata (stored in public_metadata or custom claims)
        role = payload.get("public_metadata", {}).get("role", "student")

        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing user ID"
            )

        logger.info(f"Authenticated user: {user_id} ({email}) with role: {role}")
        return ClerkUser(user_id=user_id, email=email, role=role)

    except JWTError as e:
        logger.error(f"JWT verification failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
    except Exception as e:
        logger.error(f"Token verification error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed"
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(security)
) -> ClerkUser:
    """
    FastAPI dependency to get current authenticated user.

    Usage:
        @app.get("/protected")
        async def protected_route(user: ClerkUser = Depends(get_current_user)):
            return {"user_id": user.user_id}
    """
    token = credentials.credentials
    return await verify_clerk_token(token)


async def require_student(user: ClerkUser = Security(get_current_user)) -> ClerkUser:
    """Require student role"""
    if not user.is_student() and not user.is_admin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Student access required"
        )
    return user


async def require_teacher(user: ClerkUser = Security(get_current_user)) -> ClerkUser:
    """Require teacher or admin role"""
    if not user.is_teacher() and not user.is_admin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Teacher access required"
        )
    return user


async def require_admin(user: ClerkUser = Security(get_current_user)) -> ClerkUser:
    """Require admin role"""
    if not user.is_admin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return user
