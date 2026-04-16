"""yt-dlp option factory."""

import os
from typing import Dict, Any, Optional

from config.settings import DOWNLOAD_DIR


def build_ydl_options(quality: str, format_type: str, output_template: Optional[str] = None) -> Dict[str, Any]:
    """Build yt-dlp options based on requested quality and output format."""
    options = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": False,
        "outtmpl": output_template or os.path.join(DOWNLOAD_DIR, "%(id)s.%(ext)s"),
    }

    if format_type == "mp3" or quality == "audio":
        options.update(
            {
                "format": "bestaudio/best",
                "postprocessors": [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": "192",
                    }
                ],
            }
        )
        return options

    if quality == "sd":
        options["format"] = "best[height<=720]/best"
    else:
        options["format"] = "best[height<=1080]/bestvideo+bestaudio/best"

    return options
