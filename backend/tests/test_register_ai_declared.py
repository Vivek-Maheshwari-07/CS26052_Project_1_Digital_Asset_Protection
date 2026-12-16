"""Registration acts on an upload's own AI declaration (IPTC DigitalSourceType / C2PA) instead of silently registering it
as an original work. See AI_DECLARED_POLICY in app/config.py and docs/evaluation/GATE_AUDIT.md."""
import asyncio
import io

import pytest
from fastapi import HTTPException
from PIL import Image

from app.api import register
from app.config import settings

DST = "http://cv.iptc.org/newscodes/digitalsourcetype/"


def _xmp(source_type: str) -> bytes:
    return (
        '<?xpacket begin="﻿" id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/">'
        '<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about="" '
        'xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/" '
        f'Iptc4xmpExt:DigitalSourceType="{DST}{source_type}"/></rdf:RDF></x:xmpmeta><?xpacket end="w"?>'
    ).encode("utf-8")


def _jpeg(source_type=None) -> bytes:
    buf = io.BytesIO()
    kw = {"xmp": _xmp(source_type)} if source_type else {}
    Image.new("RGB", (64, 64), (120, 90, 60)).save(buf, "JPEG", **kw)
    return buf.getvalue()


def check(data, confirmed=False, policy="block", monkeypatch=None):
    monkeypatch.setattr(settings, "AI_DECLARED_POLICY", policy)
    return asyncio.run(register.ai_declaration_check(data, confirmed))


@pytest.mark.parametrize("source_type", ["trainedAlgorithmicMedia", "compositeWithTrainedAlgorithmicMedia", "algorithmicMedia"])
def test_declared_ai_is_refused_by_default(monkeypatch, source_type):
    with pytest.raises(HTTPException) as e:
        check(_jpeg(source_type), monkeypatch=monkeypatch)
    assert e.value.status_code == 409
    d = e.value.detail
    assert d["ai_generated_declared"] is True and d["can_override"] is True
    assert any(source_type.lower() in x.lower() for x in d["details"])


def test_creator_can_confirm_and_gets_the_details_back_for_labelling(monkeypatch):
    details = check(_jpeg("trainedAlgorithmicMedia"), confirmed=True, monkeypatch=monkeypatch)
    assert details and "AI-generated" in details[0]


def test_label_policy_registers_without_asking(monkeypatch):
    assert check(_jpeg("trainedAlgorithmicMedia"), policy="label", monkeypatch=monkeypatch)


def test_off_policy_ignores_the_declaration(monkeypatch):
    assert check(_jpeg("trainedAlgorithmicMedia"), policy="off", monkeypatch=monkeypatch) is None


@pytest.mark.parametrize("source_type", [None, "digitalCapture", "minorHumanEdits", "humanEdits"])
def test_ordinary_and_human_made_uploads_are_not_touched(monkeypatch, source_type):
    assert check(_jpeg(source_type), monkeypatch=monkeypatch) is None


def test_a_broken_metadata_reader_never_blocks_registration(monkeypatch):
    def boom(_):
        raise RuntimeError("reader crashed")
    monkeypatch.setattr(register, "check_origin", boom)
    assert check(_jpeg("trainedAlgorithmicMedia"), monkeypatch=monkeypatch) is None


def test_stripped_metadata_is_invisible_known_limit(monkeypatch):
    """An AI image re-saved without its metadata carries no declaration: this check cannot tell. Pinned so the limit stays documented."""
    declared = Image.open(io.BytesIO(_jpeg("trainedAlgorithmicMedia")))
    buf = io.BytesIO()
    declared.save(buf, "JPEG")  # a re-save drops the XMP, as a screenshot or chat app does
    assert check(buf.getvalue(), monkeypatch=monkeypatch) is None
