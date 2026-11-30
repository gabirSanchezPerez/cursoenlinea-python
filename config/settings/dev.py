import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env", interpolate=False)

from .base import *  # noqa: E402, F403
from .base import FILE_UPLOAD_TEMP_DIR as _upload_temp_dir  # noqa: E402

DEBUG = True

if not os.environ.get("PRIVATE_UPLOAD_TEMP_DIR"):
    _upload_temp_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
