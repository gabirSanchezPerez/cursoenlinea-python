import re
from urllib.parse import parse_qs, urlsplit

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

_VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}")


def normalize_youtube_id(value):
    """Return a video ID from an ID or a supported HTTPS URL without network access."""
    value = value.strip()
    if _VIDEO_ID.fullmatch(value):
        return value

    if len(value) <= 4096 and not re.search(r"[\x00-\x20\x7f]", value):
        try:
            candidate = _id_from_url(value)
        except ValueError:
            candidate = ""
        if _VIDEO_ID.fullmatch(candidate):
            return candidate
    raise ValidationError(_("Indica un ID o enlace HTTPS válido de YouTube."))


def _id_from_url(value):
    url = urlsplit(value)
    if (
        url.scheme != "https"
        or url.username is not None
        or url.password is not None
        or url.port not in (None, 443)
    ):
        return ""
    video_ids = parse_qs(url.query, keep_blank_values=True).get("v", [])
    if url.hostname == "youtu.be" and not video_ids:
        return url.path.removeprefix("/")
    if (
        url.hostname in ("youtube.com", "www.youtube.com")
        and url.path == "/watch"
        and len(video_ids) == 1
    ):
        return video_ids[0]
    return ""
