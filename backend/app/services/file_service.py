"""
File storage service. Saves uploads locally by default; if USE_CLOUDINARY
is enabled and credentials are set, uploads go to Cloudinary instead and the
returned "path" is a public URL.
"""
import os
import uuid

from fastapi import UploadFile

from app.core.config import settings


def _ensure_upload_dir() -> str:
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    return settings.UPLOAD_DIR


def save_upload(file: UploadFile, subfolder: str = "misc") -> str:
    """Saves an UploadFile to disk (or Cloudinary) and returns a stored path/URL."""
    contents = file.file.read()
    file.file.seek(0)

    if settings.USE_CLOUDINARY and settings.CLOUDINARY_CLOUD_NAME:
        import cloudinary
        import cloudinary.uploader

        cloudinary.config(
            cloud_name=settings.CLOUDINARY_CLOUD_NAME,
            api_key=settings.CLOUDINARY_API_KEY,
            api_secret=settings.CLOUDINARY_API_SECRET,
        )
        result = cloudinary.uploader.upload(contents, folder=f"bugreport-ai/{subfolder}")
        return result["secure_url"]

    base_dir = _ensure_upload_dir()
    folder = os.path.join(base_dir, subfolder)
    os.makedirs(folder, exist_ok=True)
    ext = os.path.splitext(file.filename or "")[1]
    filename = f"{uuid.uuid4()}{ext}"
    filepath = os.path.join(folder, filename)
    with open(filepath, "wb") as f:
        f.write(contents)
    return filepath


def read_file_bytes(path: str) -> bytes:
    with open(path, "rb") as f:
        return f.read()


def read_text_file(path: str) -> str:
    with open(path, "r", errors="ignore") as f:
        return f.read()
