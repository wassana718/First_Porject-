"""Response models used between controller and HTTP handler."""

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Any


@dataclass
class JsonResponse:
    """Standard JSON response payload."""

    payload: Dict[str, Any]
    status_code: int = 200


@dataclass
class FileResponse:
    """Binary file response payload."""

    file_path: Path
    download_name: str
    content_type: str = "application/octet-stream"
