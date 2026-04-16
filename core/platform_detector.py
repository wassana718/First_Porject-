"""Platform detection helpers."""


def detect_platform(url: str) -> str:
    """Infer a source platform from a media URL."""
    normalized_url = url.lower()
    platform_patterns = {
        "instagram": ("instagram.com", "instagr.am"),
        "tiktok": ("tiktok.com",),
        "twitter": ("twitter.com", "x.com"),
        "youtube": ("youtube.com", "youtu.be"),
        "facebook": ("facebook.com", "fb.watch"),
        "pinterest": ("pinterest.com", "pin.it"),
        "snapchat": ("snapchat.com",),
        "reddit": ("reddit.com",),
    }

    for platform, patterns in platform_patterns.items():
        if any(pattern in normalized_url for pattern in patterns):
            return platform
    return "unknown"
