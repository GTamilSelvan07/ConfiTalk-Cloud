"""
Webhook Endpoints
Handle webhooks from external services (Clerk, etc.)
"""
import logging
import hmac
import hashlib
from fastapi import APIRouter, HTTPException, Header, Request, status

from app.core.config import settings
from app.core.database import DatabaseHelper

logger = logging.getLogger(__name__)

router = APIRouter()


def verify_clerk_webhook(payload: bytes, signature: str) -> bool:
    """
    Verify Clerk webhook signature using HMAC.

    Args:
        payload: Raw request body bytes
        signature: Signature from svix-signature header

    Returns:
        True if signature is valid
    """
    try:
        # Clerk uses Svix for webhooks
        # Signature format: "v1,<timestamp>,<signature>"
        parts = signature.split(',')
        if len(parts) < 3:
            return False

        timestamp = parts[1]
        expected_signature = parts[2]

        # Create signed payload
        signed_payload = f"{timestamp}.{payload.decode('utf-8')}"

        # Calculate HMAC
        secret = settings.CLERK_WEBHOOK_SECRET.encode()
        calculated_signature = hmac.new(
            secret,
            signed_payload.encode(),
            hashlib.sha256
        ).hexdigest()

        return hmac.compare_digest(expected_signature, calculated_signature)

    except Exception as e:
        logger.error(f"Webhook signature verification failed: {e}")
        return False


@router.post("/clerk")
async def clerk_webhook(
    request: Request,
    svix_id: str = Header(None, alias="svix-id"),
    svix_timestamp: str = Header(None, alias="svix-timestamp"),
    svix_signature: str = Header(None, alias="svix-signature")
):
    """
    Handle Clerk user events (user.created, user.updated).
    Syncs user data from Clerk to Supabase.

    Clerk sends webhooks for:
    - user.created: New user registered
    - user.updated: User profile updated
    - user.deleted: User deleted (optional handling)
    """
    # Read raw body for signature verification
    body = await request.body()

    # Verify webhook signature
    if not svix_signature or not verify_clerk_webhook(body, svix_signature):
        logger.warning("Invalid webhook signature")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid webhook signature"
        )

    # Parse JSON payload
    import json
    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON payload"
        )

    event_type = payload.get("type")
    data = payload.get("data", {})

    logger.info(f"Received Clerk webhook: {event_type}")

    try:
        if event_type in ["user.created", "user.updated"]:
            # Extract user data
            clerk_id = data.get("id")
            email_addresses = data.get("email_addresses", [])
            primary_email = next(
                (e["email_address"] for e in email_addresses if e.get("primary")),
                None
            )

            if not clerk_id or not primary_email:
                logger.warning(f"Missing clerk_id or email in webhook data")
                return {"success": False, "error": "Missing required fields"}

            # Extract name
            first_name = data.get("first_name", "")
            last_name = data.get("last_name", "")
            full_name = f"{first_name} {last_name}".strip() if first_name or last_name else None

            # Extract avatar
            avatar_url = data.get("profile_image_url") or data.get("image_url")

            # Extract role from metadata (default: student)
            public_metadata = data.get("public_metadata", {})
            role = public_metadata.get("role", "student")

            # Create or update user in Supabase
            user = await DatabaseHelper.create_or_update_user(
                clerk_id=clerk_id,
                email=primary_email,
                full_name=full_name,
                avatar_url=avatar_url,
                role=role
            )

            logger.info(f"Synced user {clerk_id} to database")
            return {"success": True, "user_id": user.get("id")}

        elif event_type == "user.deleted":
            # Optional: Handle user deletion
            clerk_id = data.get("id")
            # You might want to soft-delete or anonymize user data
            logger.info(f"User deleted: {clerk_id}")
            return {"success": True, "message": "User deletion logged"}

        else:
            logger.warning(f"Unhandled webhook event type: {event_type}")
            return {"success": True, "message": "Event type not handled"}

    except Exception as e:
        logger.error(f"Webhook processing failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Webhook processing failed: {str(e)}"
        )
