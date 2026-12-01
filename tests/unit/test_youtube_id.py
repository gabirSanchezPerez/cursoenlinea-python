import pytest
from django.core.exceptions import ValidationError

VIDEO_ID = "AbCd1234_-Z"


@pytest.mark.parametrize(
    "value",
    [
        VIDEO_ID,
        f"  {VIDEO_ID}  ",
        f"https://www.youtube.com/watch?t=5&v={VIDEO_ID}",
        f"https://youtube.com:443/watch?v={VIDEO_ID}",
        f"https://youtu.be/{VIDEO_ID}?si=example",
    ],
)
def test_normalizes_supported_youtube_inputs(value):
    from apps.materials.youtube import normalize_youtube_id

    assert normalize_youtube_id(value) == VIDEO_ID


@pytest.mark.parametrize(
    "value",
    [
        "",
        "short",
        "ABCñ1234_-Z",
        f"http://youtu.be/{VIDEO_ID}",
        f"https://www.youtube.com.example.org/watch?v={VIDEO_ID}",
        f"https://user:pass@youtu.be/{VIDEO_ID}",
        f"https://youtu.be:444/{VIDEO_ID}",
        f"https://youtu.be/{VIDEO_ID}/other",
        f"https://youtu.be/{VIDEO_ID}?v=Other123456",
        f"https://youtube.com/watch?v={VIDEO_ID}&v={VIDEO_ID}",
        f"https://youtube.com\n/watch?v={VIDEO_ID}",
        f"https://youtube.com/embed/{VIDEO_ID}",
        f"https://youtu.be:bad/{VIDEO_ID}",
    ],
)
def test_rejects_invalid_or_ambiguous_youtube_inputs(value):
    from apps.materials.youtube import normalize_youtube_id

    with pytest.raises(ValidationError):
        normalize_youtube_id(value)
