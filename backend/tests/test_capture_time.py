"""Capture times are display-only: a missing, broken or odd value must never break a check."""
import io

from PIL import Image

from app.capture_time import capture_time, capture_times_for


def _jpeg(dt=None, sub=None):
    img = Image.new("RGB", (64, 48), (120, 130, 140))
    buf = io.BytesIO()
    if dt:
        exif = Image.Exif()
        ifd = {36867: dt}
        if sub:
            ifd[37521] = sub
        exif[0x8769] = ifd
        img.save(buf, "JPEG", exif=exif)
    else:
        img.save(buf, "JPEG")
    return buf.getvalue()


def test_reads_the_capture_time_with_the_sub_second_part():
    t = capture_time(_jpeg("2017:02:27 18:12:19", "434"))
    assert t["text"] == "2017-02-27 18:12:19.434"
    assert capture_time(_jpeg("2017:02:27 18:12:19"))["text"] == "2017-02-27 18:12:19"


def test_missing_or_unreadable_metadata_is_none_not_an_error():
    assert capture_time(_jpeg()) is None
    assert capture_time(b"not an image") is None
    assert capture_time(None) is None
    assert capture_time(_jpeg("garbage in the field")) is None


def test_gap_between_the_suspect_and_each_claimed_work():
    works = {"a": _jpeg("2017:02:27 18:12:16", "957"), "b": _jpeg(), "c": None}
    info = capture_times_for(_jpeg("2017:02:27 18:12:19", "434"), ["a", "b", "c", "missing"], lambda w: works[w])
    assert info["suspect"]["text"] == "2017-02-27 18:12:19.434"
    assert info["gap_seconds"] == {"a": 2.477}          # only works that carry a capture time have a gap
    assert info["works"]["b"] is None and info["works"]["c"] is None and info["works"]["missing"] is None


def test_a_suspect_without_a_capture_time_gives_no_gaps():
    info = capture_times_for(_jpeg(), ["a"], lambda w: _jpeg("2017:02:27 18:12:16"))
    assert info["suspect"] is None and info["gap_seconds"] == {}
