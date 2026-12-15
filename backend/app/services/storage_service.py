import hashlib
import os
import tempfile
import uuid
from pathlib import Path

import boto3
from botocore.client import Config

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.core.security import ALLOWED_UPLOAD_EXTENSIONS, MAX_UPLOAD_BYTES, matches_magic_bytes

settings = get_settings()
LOCAL_FALLBACK_DIR = Path(tempfile.gettempdir()) / "sms_bmc_files"
LOCAL_FALLBACK_DIR.mkdir(parents=True, exist_ok=True)


def _s3_client(endpoint: str | None = None):
    return boto3.client(
        "s3",
        endpoint_url=endpoint or settings.MINIO_ENDPOINT,
        aws_access_key_id=settings.MINIO_ACCESS_KEY,
        aws_secret_access_key=settings.MINIO_SECRET_KEY,
        region_name=settings.MINIO_REGION,
        config=Config(signature_version="s3v4"),
    )


def ensure_bucket() -> bool:
    try:
        client = _s3_client()
        existing = [b["Name"] for b in client.list_buckets().get("Buckets", [])]
        if settings.MINIO_BUCKET not in existing:
            client.create_bucket(Bucket=settings.MINIO_BUCKET)
        return True
    except Exception:
        return False


def validate_and_store_file(filename: str, content_type: str, data: bytes) -> dict:
    ext = os.path.splitext(filename or "")[1].lower()
    if ext not in ALLOWED_UPLOAD_EXTENSIONS:
        raise AppException(
            415,
            "ERR_UNSUPPORTED_MEDIA_TYPE",
            f"File extension '{ext}' is not allowed. Permitted: {', '.join(sorted(ALLOWED_UPLOAD_EXTENSIONS))}",
        )
    if len(data) > MAX_UPLOAD_BYTES:
        raise AppException(413, "ERR_FILE_TOO_LARGE", "Uploaded file exceeds 10 MB limit")
    if not matches_magic_bytes(ext, data):
        raise AppException(
            400,
            "ERR_INVALID_FILE_SIGNATURE",
            f"File binary signature does not match extension '{ext}'",
        )

    storage_key = f"uploads/{uuid.uuid4().hex}{ext}"
    sha256 = hashlib.sha256(data).hexdigest()

    stored_in_s3 = False
    try:
        ensure_bucket()
        client = _s3_client()
        client.put_object(
            Bucket=settings.MINIO_BUCKET,
            Key=storage_key,
            Body=data,
            ContentType=content_type or "application/octet-stream",
        )
        stored_in_s3 = True
    except Exception:
        pass

    if not stored_in_s3:
        local_path = LOCAL_FALLBACK_DIR / storage_key.replace("/", "_")
        local_path.write_bytes(data)

    return {
        "storage_key": storage_key,
        "original_name": filename,
        "content_type": content_type or "application/octet-stream",
        "size_bytes": len(data),
        "sha256": sha256,
    }


def read_stored_file(storage_key: str) -> bytes | None:
    try:
        client = _s3_client()
        obj = client.get_object(Bucket=settings.MINIO_BUCKET, Key=storage_key)
        return obj["Body"].read()
    except Exception:
        local_path = LOCAL_FALLBACK_DIR / storage_key.replace("/", "_")
        if local_path.exists():
            return local_path.read_bytes()
        return None


def generate_presigned_url(storage_key: str, expires_seconds: int = 900) -> str:
    """Returns a 15-minute (900s) AWS SigV4 presigned GET URL."""
    client = _s3_client(endpoint=settings.MINIO_PUBLIC_ENDPOINT)
    return client.generate_presigned_url(
        ClientMethod="get_object",
        Params={"Bucket": settings.MINIO_BUCKET, "Key": storage_key},
        ExpiresIn=expires_seconds,
    )


def check_minio_health() -> str:
    try:
        client = _s3_client()
        client.list_buckets()
        return "UP"
    except Exception:
        return "DEGRADED"
