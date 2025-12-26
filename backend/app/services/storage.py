"""
Storage Service
Cloudflare R2 Integration for Audio Files and Reports
"""
import logging
from typing import Optional
import boto3
from botocore.exceptions import ClientError

from app.core.config import settings

logger = logging.getLogger(__name__)


class R2Storage:
    """Cloudflare R2 storage service (S3-compatible)"""

    def __init__(self):
        self.client = boto3.client(
            's3',
            endpoint_url=settings.R2_ENDPOINT,
            aws_access_key_id=settings.R2_ACCESS_KEY_ID,
            aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
            region_name='auto'  # R2 uses 'auto' for region
        )
        self.bucket_name = settings.R2_BUCKET_NAME
        self.public_url = settings.R2_PUBLIC_URL

    async def upload_audio(
        self,
        audio_data: bytes,
        user_id: str,
        session_id: str,
        file_extension: str = "mp3"
    ) -> str:
        """
        Upload audio file to R2.

        Args:
            audio_data: Audio file bytes
            user_id: User ID for organizing files
            session_id: Session ID
            file_extension: File extension (default: mp3)

        Returns:
            Public URL of uploaded file
        """
        try:
            # Generate object key
            object_key = f"audio/{user_id}/{session_id}.{file_extension}"

            # Upload to R2
            self.client.put_object(
                Bucket=self.bucket_name,
                Key=object_key,
                Body=audio_data,
                ContentType=f"audio/{file_extension}",
            )

            # Generate public URL
            if self.public_url:
                url = f"{self.public_url}/{object_key}"
            else:
                url = f"{settings.R2_ENDPOINT}/{self.bucket_name}/{object_key}"

            logger.info(f"Uploaded audio to R2: {object_key}")
            return url

        except ClientError as e:
            logger.error(f"R2 upload failed: {e}")
            raise Exception(f"Storage upload failed: {str(e)}")

    async def upload_report(
        self,
        html_content: str,
        user_id: str,
        session_id: str
    ) -> str:
        """
        Upload HTML report to R2.

        Args:
            html_content: HTML report content
            user_id: User ID
            session_id: Session ID

        Returns:
            Public URL of uploaded report
        """
        try:
            object_key = f"reports/{user_id}/{session_id}.html"

            self.client.put_object(
                Bucket=self.bucket_name,
                Key=object_key,
                Body=html_content.encode('utf-8'),
                ContentType="text/html",
            )

            if self.public_url:
                url = f"{self.public_url}/{object_key}"
            else:
                url = f"{settings.R2_ENDPOINT}/{self.bucket_name}/{object_key}"

            logger.info(f"Uploaded report to R2: {object_key}")
            return url

        except ClientError as e:
            logger.error(f"R2 report upload failed: {e}")
            raise Exception(f"Report upload failed: {str(e)}")

    async def delete_file(self, object_key: str) -> bool:
        """Delete file from R2"""
        try:
            self.client.delete_object(
                Bucket=self.bucket_name,
                Key=object_key
            )
            logger.info(f"Deleted from R2: {object_key}")
            return True
        except ClientError as e:
            logger.error(f"R2 delete failed: {e}")
            return False

    async def get_file_url(self, object_key: str, expires_in: int = 3600) -> str:
        """
        Generate presigned URL for temporary access.

        Args:
            object_key: Object key in R2
            expires_in: URL expiration in seconds (default: 1 hour)

        Returns:
            Presigned URL
        """
        try:
            url = self.client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': object_key
                },
                ExpiresIn=expires_in
            )
            return url
        except ClientError as e:
            logger.error(f"Failed to generate presigned URL: {e}")
            raise Exception(f"Failed to generate file URL: {str(e)}")


# Singleton instance
_storage_instance: Optional[R2Storage] = None


def get_storage() -> R2Storage:
    """Get or create storage service instance"""
    global _storage_instance
    if _storage_instance is None:
        _storage_instance = R2Storage()
    return _storage_instance
