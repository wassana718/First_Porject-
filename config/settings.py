"""Application settings and static configuration values."""

import os

# Networking
HOST = "0.0.0.0"
PORT = 5000

# Storage
DOWNLOAD_DIR = "downloads"

# Public API output
SUPPORTED_PLATFORMS = [
    {"id": "instagram", "name": "Instagram"},
    {"id": "tiktok", "name": "TikTok"},
    {"id": "twitter", "name": "X / Twitter"},
    {"id": "youtube", "name": "YouTube"},
    {"id": "facebook", "name": "Facebook"},
    {"id": "pinterest", "name": "Pinterest"},
    {"id": "snapchat", "name": "Snapchat"},
    {"id": "reddit", "name": "Reddit"},
]


def ensure_download_dir() -> None:
    """Create runtime download directory if it does not exist."""
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
