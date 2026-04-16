"""Business logic for extracting metadata and downloading media."""

import os
import uuid
from pathlib import Path
from typing import Dict, Any, List

import yt_dlp

from config.settings import DOWNLOAD_DIR
from core.platform_detector import detect_platform
from core.ydl_options import build_ydl_options


class MediaService:
    """Service layer that encapsulates yt-dlp interactions."""

    def analyze_url(self, url: str, quality: str, format_type: str) -> Dict[str, Any]:
        """Extract media details without downloading files."""
        options = build_ydl_options(quality, format_type)
        options["skip_download"] = True

        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=False)

        media_items = self._build_media_items(info)
        return {
            "success": True,
            "platform": detect_platform(url),
            "media_count": len(media_items),
            "media": media_items,
            "title": info.get("title", ""),
        }

    def download_media(self, url: str, quality: str, format_type: str) -> Path:
        """Download media and return the final generated file path."""
        file_id = str(uuid.uuid4())[:8]
        output_template = os.path.join(DOWNLOAD_DIR, "{0}.%(ext)s".format(file_id))
        options = build_ydl_options(quality, format_type, output_template=output_template)

        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=True)
            prepared_filename = Path(ydl.prepare_filename(info))

        resolved_file = self._resolve_output_path(prepared_filename, file_id)
        if not resolved_file.exists():
            raise FileNotFoundError("File download failed")
        return resolved_file

    @staticmethod
    def cleanup_file(file_path: Path) -> None:
        """Remove temporary downloaded media file."""
        try:
            file_path.unlink(missing_ok=True)
        except OSError:
            # Cleanup failure should not break a successful client response.
            pass

    @staticmethod
    def _build_media_items(info: Dict[str, Any]) -> List[Dict[str, str]]:
        """Normalize yt-dlp metadata into a consistent API response schema."""
        media_items: List[Dict[str, str]] = []
        default_thumbnail = info.get("thumbnail", "")

        if "entries" in info:
            for entry in info["entries"]:
                if not entry:
                    continue
                media_items.append(
                    {
                        "type": "video" if entry.get("duration") else "image",
                        "thumbnail": entry.get("thumbnail", default_thumbnail),
                        "duration": str(entry.get("duration", 0)),
                        "url": entry.get("url", entry.get("webpage_url", "")),
                        "title": entry.get("title", "Untitled"),
                    }
                )
            return media_items

        media_items.append(
            {
                "type": "video" if info.get("duration") else "image",
                "thumbnail": default_thumbnail,
                "duration": str(info.get("duration", 0)),
                "url": info.get("url", ""),
                "title": info.get("title", "Untitled"),
            }
        )
        return media_items

    @staticmethod
    def _resolve_output_path(prepared_filename: Path, file_id: str) -> Path:
        """
        Resolve final output file path.

        yt-dlp post-processing (e.g., mp3 conversion) can change extension after
        prepare_filename is calculated, so we fallback to matching by generated id.
        """
        if prepared_filename.exists():
            return prepared_filename

        download_dir = Path(DOWNLOAD_DIR)
        candidates = sorted(
            (path for path in download_dir.glob(file_id + ".*") if path.is_file()),
            key=lambda path: path.stat().st_mtime,
            reverse=True,
        )
        return candidates[0] if candidates else prepared_filename
