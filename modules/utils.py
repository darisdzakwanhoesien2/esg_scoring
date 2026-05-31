import os
import re
from pathlib import Path

UPLOAD_DIR = "uploads"

_FILENAME_SAFE_CHARS = re.compile(r"[^A-Za-z0-9._-]+")

def _safe_filename(name: str) -> str:
    """
    Best-effort filename sanitizer to avoid path traversal and odd characters.
    Keeps only alnum + . _ - and collapses the rest to underscores.
    """
    base_name = Path(name).name  # strips any directory components
    cleaned = _FILENAME_SAFE_CHARS.sub("_", base_name).strip("._")
    return cleaned or "upload"

def save_uploaded_file(uploaded_file, question_id):
    """
    Persist an uploaded file to disk under `uploads/`.

    Uses a sanitized filename to prevent accidental path traversal and to keep
    filenames portable across filesystems.
    """
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    safe_name = _safe_filename(getattr(uploaded_file, "name", "upload"))
    safe_qid = _safe_filename(str(question_id))
    file_path = os.path.join(UPLOAD_DIR, f"{safe_qid}_{safe_name}")
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return file_path
