from datetime import datetime
from pathlib import Path
from uuid import uuid4

import oss2
from fastapi import UploadFile

from app.config.settings import settings
from app.utils.exceptions import AppException


ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}

MAX_IMAGE_SIZE = 5 * 1024 * 1024


def get_bucket():
    if not settings.oss_enabled:
        raise AppException(message="OSS 未启用，请先配置 OSS 环境变量", code=500)

    if not all(
        [
            settings.oss_endpoint,
            settings.oss_bucket_name,
            settings.oss_access_key_id,
            settings.oss_access_key_secret,
        ]
    ):
        raise AppException(message="OSS 配置不完整", code=500)

    auth = oss2.Auth(settings.oss_access_key_id, settings.oss_access_key_secret)
    return oss2.Bucket(auth, settings.oss_endpoint, settings.oss_bucket_name)


def build_public_url(object_key: str) -> str:
    if settings.oss_public_base_url:
        return f"{settings.oss_public_base_url.rstrip('/')}/{object_key}"

    endpoint = settings.oss_endpoint.replace("https://", "").replace("http://", "")
    return f"https://{settings.oss_bucket_name}.{endpoint}/{object_key}"


async def upload_image_to_oss(file: UploadFile) -> dict:
    suffix = ALLOWED_IMAGE_TYPES.get(file.content_type or "")

    if not suffix:
        raise AppException(message="仅支持 jpg、png、webp、gif 图片", code=400)

    content = await file.read()

    if len(content) > MAX_IMAGE_SIZE:
        raise AppException(message="图片大小不能超过 5MB", code=400)

    original_suffix = Path(file.filename or "").suffix.lower()
    if original_suffix in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
        suffix = ".jpg" if original_suffix == ".jpeg" else original_suffix

    today = datetime.now().strftime("%Y/%m/%d")
    object_key = f"shop/{today}/{uuid4().hex}{suffix}"

    if not settings.oss_enabled:
        upload_dir = Path(settings.local_upload_dir) / today
        upload_dir.mkdir(parents=True, exist_ok=True)

        local_path = upload_dir / f"{uuid4().hex}{suffix}"
        local_path.write_bytes(content)
        url_path = local_path.as_posix()

        return {
            "object_key": url_path,
            "url": f"{settings.app_base_url.rstrip('/')}/{url_path}",
            "storage": "local",
        }

    bucket = get_bucket()
    bucket.put_object(object_key, content, headers={"Content-Type": file.content_type})

    return {
        "object_key": object_key,
        "url": build_public_url(object_key),
        "storage": "oss",
    }
