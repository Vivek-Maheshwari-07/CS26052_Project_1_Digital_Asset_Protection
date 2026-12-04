import asyncio
import io

import pytest
from PIL import Image

from app.booth_reset import reset
from app.config import settings
from tests.test_api import generate_sample_image, register


@pytest.fixture
def booth(monkeypatch):
    monkeypatch.setattr(settings, "BOOTH_MODE", True)
    monkeypatch.setattr(settings, "BOOTH_GALLERY_USERNAME", "alice")


def guest_headers(client):
    r = client.post("/api/booth/session")
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def check(client, headers, image=None):
    return client.post("/api/works/check", files={"image": ("x.jpg", image or generate_sample_image(), "image/jpeg")},
                       headers=headers)


def test_booth_is_off_by_default(client, override_db, monkeypatch):
    monkeypatch.setattr(settings, "BOOTH_MODE", False)  # the default, whatever backend/.env says
    monkeypatch.setattr(settings, "BOOTH_GALLERY_USERNAME", "")
    assert client.get("/api/booth").json() == {"enabled": False, "ready": False, "gallery": []}
    assert client.post("/api/booth/session").status_code == 404


def test_no_guest_sessions_until_the_gallery_account_exists(client, override_db, booth):
    assert client.get("/api/booth").json()["ready"] is False
    assert client.post("/api/booth/session").status_code == 503


def test_guest_checks_search_the_booth_gallery(client, signup, booth):
    alice = signup()
    assert register(client, alice, title="Sunset").status_code == 200
    status = client.get("/api/booth").json()
    assert status["ready"] is True and [w["title"] for w in status["gallery"]] == ["Sunset"]

    guest = guest_headers(client)
    assert client.get("/api/auth/me", headers=guest).json()["is_guest"] is True

    result = check(client, guest).json()
    assert result["results"][0]["title"] == "Sunset"
    assert result["results"][0]["is_own"] is False
    assert result["top_verdict"] != "no_match"

    # The guest's history is theirs alone; the gallery owner never sees visitors' uploads.
    assert [c["id"] for c in client.get("/api/checks", headers=guest).json()] == [result["id"]]
    assert client.get("/api/checks", headers=alice).json() == []


def test_guests_get_separate_histories_and_cannot_register(client, signup, booth):
    signup()
    first, second = guest_headers(client), guest_headers(client)
    check(client, first)
    assert client.get("/api/checks", headers=second).json() == []
    r = register(client, first)
    assert r.status_code == 403


def test_guest_sessions_end_when_booth_mode_is_switched_off(client, signup, booth, monkeypatch):
    signup()
    guest = guest_headers(client)
    monkeypatch.setattr(settings, "BOOTH_MODE", False)
    assert client.get("/api/auth/me", headers=guest).status_code == 401


def test_booth_reset_removes_guests_and_their_uploads(client, signup, booth, override_db):
    alice = signup()
    register(client, alice, title="Sunset")
    guest = guest_headers(client)
    check(client, guest)

    summary = asyncio.run(reset(override_db))
    assert summary == {"guests": 1, "checks": 1, "images": 1, "kept": 0}
    assert client.get("/api/auth/me", headers=guest).status_code == 401
    assert [w["title"] for w in client.get("/api/works", headers=alice).json()] == ["Sunset"]


def unrelated_image():
    buf = io.BytesIO()
    Image.effect_noise((320, 240), 90).convert("RGB").save(buf, format="JPEG")
    return buf.getvalue()


def label(client, headers, check_id, copied=None, keep=False):
    return client.post("/api/booth/attempts", headers=headers,
                       json={"check_id": check_id, "copied_work_id": copied, "keep": keep})


def test_scoreboard_counts_what_visitors_say_they_uploaded(client, signup, booth):
    alice = signup()
    sunset = register(client, alice, title="Sunset").json()["id"]
    assert client.get("/api/booth/score").json()["attempts"] == 0
    guest = guest_headers(client)

    # A copy we recognised, a copy we missed, and an unrelated image we rightly ignored
    hit = check(client, guest).json()
    r = label(client, guest, hit["id"], copied=sunset).json()
    assert r["outcome"] == "caught" and r["fooled"] is False

    miss = check(client, guest, unrelated_image()).json()
    assert miss["top_verdict"] == "no_match"
    assert label(client, guest, miss["id"], copied=sunset).json()["fooled"] is True

    other = check(client, guest, unrelated_image()).json()
    assert label(client, guest, other["id"]).json()["outcome"] == "clean"

    assert client.get("/api/booth/score").json() == {
        "attempts": 2, "caught": 1, "fooled": 1, "false_alarms": 0, "not_copies": 1}

    # Answering again replaces the row instead of adding one
    assert label(client, guest, miss["id"]).json()["score"]["attempts"] == 1


def test_only_a_guest_can_label_their_own_check_against_a_gallery_work(client, signup, booth):
    alice = signup()
    register(client, alice, title="Sunset")
    guest, stranger = guest_headers(client), guest_headers(client)
    mine = check(client, guest).json()["id"]

    assert label(client, stranger, mine).status_code == 404
    assert label(client, guest, mine, copied="not-a-work").status_code == 400
    assert label(client, alice, check(client, alice).json()["id"]).status_code == 403


def test_reset_keeps_the_tally_and_only_the_images_visitors_agreed_to(client, signup, booth, override_db):
    alice = signup()
    sunset = register(client, alice, title="Sunset").json()["id"]
    guest = guest_headers(client)
    label(client, guest, check(client, guest).json()["id"], copied=sunset, keep=True)
    label(client, guest, check(client, guest).json()["id"], copied=sunset)

    assert asyncio.run(reset(override_db)) == {"guests": 1, "checks": 2, "images": 1, "kept": 1}
    assert client.get("/api/booth/score").json()["caught"] == 2

    assert asyncio.run(reset(override_db, scoreboard=True))["images"] == 1
    assert client.get("/api/booth/score").json()["attempts"] == 0


def test_heic_upload_is_accepted_and_stored_as_jpeg(client, signup):
    alice = signup()
    buf = io.BytesIO()
    Image.open(io.BytesIO(generate_sample_image())).save(buf, format="HEIF")

    r = register(client, alice, image=buf.getvalue())
    assert r.status_code == 200, r.text
    assert r.json()["image_url"].split("?")[0].endswith(".jpg")

    # The JPEG a phone would share later still matches the HEIC original.
    assert check(client, alice).json()["top_verdict"] != "no_match"


def test_phone_link_gives_lan_url_and_qr(client, override_db, monkeypatch):
    from app.api import booth
    monkeypatch.setattr(booth.settings, "BOOTH_MODE", True)
    monkeypatch.setattr(booth, "lan_ip", lambda: "192.168.43.7")
    r = client.get("/api/booth/link?port=5173")
    assert r.status_code == 200
    body = r.json()
    assert body["url"] == "http://192.168.43.7:5173/booth"
    assert body["reachable"] is True
    assert body["qr"].startswith("data:image/png;base64,")


def test_phone_link_is_404_when_booth_mode_off(client, override_db, monkeypatch):
    from app.api import booth
    monkeypatch.setattr(booth.settings, "BOOTH_MODE", False)
    assert client.get("/api/booth/link").status_code == 404
