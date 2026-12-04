"""Capture times of photographs (EXIF), for DISPLAY only.

They are shown next to a claim so that a reviewer can see, for example, that a 'match' was taken three seconds after the registered
photograph. They never change a verdict or a grade. Metadata can be missing (shared copies usually lose it) and can be rewritten by
anyone, so its absence or its value is never evidence of anything on its own.
"""
import io
from datetime import datetime
from typing import Callable, Dict, Iterable, Optional

from PIL import Image

_EXIF_IFD, _DATETIME_ORIGINAL, _DATETIME, _SUBSEC_ORIGINAL = 0x8769, 36867, 306, 37521


def capture_time(image_bytes: Optional[bytes]) -> Optional[dict]:
    """{'text': '2017-02-27 18:12:19.434', 'epoch': float} from the EXIF capture time, or None when the file has none."""
    if not image_bytes:
        return None
    try:
        with Image.open(io.BytesIO(image_bytes)) as im:
            exif = im.getexif()
            sub = exif.get_ifd(_EXIF_IFD)
            raw = sub.get(_DATETIME_ORIGINAL) or exif.get(_DATETIME)
            if not raw:
                return None
            t = datetime.strptime(str(raw).strip(), "%Y:%m:%d %H:%M:%S")
            frac = 0.0
            ss = sub.get(_SUBSEC_ORIGINAL)
            if ss is not None and str(ss).strip().isdigit():
                frac = float("0." + str(ss).strip())
            t = t.replace(microsecond=int(round(frac * 1_000_000)))
            return {"text": t.strftime("%Y-%m-%d %H:%M:%S") + (f".{int(round(frac * 1000)):03d}" if frac else ""),
                    "epoch": t.timestamp()}
    except Exception:  # noqa: BLE001  unreadable metadata is simply "no capture time"
        return None


def capture_times_for(suspect_bytes: bytes, work_ids: Iterable[str], read_work_bytes: Callable[[str], Optional[bytes]]) -> Dict:
    """{'suspect': {...}|None, 'works': {work_id: {...}|None}, 'gap_seconds': {work_id: float}} for the works that carry a claim."""
    suspect = capture_time(suspect_bytes)
    works, gaps = {}, {}
    for wid in work_ids:
        try:
            works[wid] = capture_time(read_work_bytes(wid))
        except Exception:  # noqa: BLE001
            works[wid] = None
        if suspect and works[wid]:
            gaps[wid] = round(abs(suspect["epoch"] - works[wid]["epoch"]), 3)
    return {"suspect": suspect, "works": works, "gap_seconds": gaps}
