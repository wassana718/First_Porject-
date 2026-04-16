"""Controller layer for request validation and response shaping."""

from pathlib import Path
from typing import Any, Dict, Optional

import yt_dlp

from config.settings import SUPPORTED_PLATFORMS
from models.response_models import JsonResponse, FileResponse
from services.media_service import MediaService


class ApiController:
    """Thin orchestrator between HTTP transport and business services."""

    def __init__(self, media_service: MediaService) -> None:
        self.media_service = media_service

    def list_platforms(self) -> JsonResponse:
        return JsonResponse(payload={"platforms": SUPPORTED_PLATFORMS})

    def grab_media(self, body: Dict[str, Any]) -> JsonResponse:
        url = str(body.get("url", "")).strip()
        quality = str(body.get("quality", "hd"))
        format_type = str(body.get("format", "mp4"))

        validation_error = self._validate_url(url)
        if validation_error:
            return validation_error

        try:
            payload = self.media_service.analyze_url(url, quality, format_type)
            return JsonResponse(payload=payload)
        except yt_dlp.utils.DownloadError as error:
            return JsonResponse(
                payload={
                    "error": (
                        "Could not process this URL. "
                        "The post may be private or invalid. {0}".format(str(error))
                    )
                },
                status_code=400,
            )
        except Exception as error:  # Defensive safety net for production stability.
            return JsonResponse(payload={"error": "Server error: {0}".format(str(error))}, status_code=500)

    def download_media(self, body: Dict[str, Any]) -> Any:
        url = str(body.get("url", "")).strip()
        quality = str(body.get("quality", "hd"))
        format_type = str(body.get("format", "mp4"))

        validation_error = self._validate_url(url)
        if validation_error:
            return validation_error

        try:
            file_path = self.media_service.download_media(url, quality, format_type)
            return FileResponse(
                file_path=file_path,
                download_name="snapgrab_{0}{1}".format(file_path.stem, file_path.suffix),
            )
        except FileNotFoundError:
            return JsonResponse(payload={"error": "File download failed"}, status_code=500)
        except Exception as error:  # Keep behavior user-friendly while preserving error visibility.
            return JsonResponse(payload={"error": str(error)}, status_code=500)

    @staticmethod
    def cleanup_download(file_path: Path) -> None:
        MediaService.cleanup_file(file_path)

    @staticmethod
    def _validate_url(url: str) -> Optional[JsonResponse]:
        if not url:
            return JsonResponse(payload={"error": "No URL provided"}, status_code=400)
        if not url.startswith("http"):
            return JsonResponse(payload={"error": "Invalid URL format"}, status_code=400)
        return None
