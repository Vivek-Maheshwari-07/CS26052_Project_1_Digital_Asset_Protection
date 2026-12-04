"""Uploaded works, suspects and evidence images are private: only a signed, unexpired link opens them."""
import os
import time

from app import storage


def _store(name="a.jpg", data=b"\xff\xd8\xff\xe0fake-jpeg"):
    rel = storage.save_image(data, "JPEG", name=name.rsplit(".", 1)[0], folder="evidence/c1")
    return rel


def test_signed_link_serves_the_file_and_marks_it_private(client):
    rel = _store()
    r = client.get(storage.image_url(rel))
    assert r.status_code == 200 and r.content.startswith(b"\xff\xd8")
    assert "private" in r.headers["cache-control"] and r.headers["x-content-type-options"] == "nosniff"


def test_no_signature_a_wrong_signature_or_an_expired_link_is_refused(client):
    rel = _store()
    assert client.get(f"/uploads/{rel}").status_code == 403                      # the old public URL no longer works
    url = storage.image_url(rel)
    assert client.get(url[:-1] + ("0" if url[-1] != "0" else "1")).status_code == 403   # tampered signature
    exp = int(time.time()) - 5
    assert client.get(f"/uploads/{rel}?exp={exp}&sig={storage._signature(rel, exp)}").status_code == 403   # expired
    assert client.get(f"/uploads/{rel}?exp=abc&sig=x").status_code == 403


def test_a_signature_for_one_file_does_not_open_another(client):
    a, b = _store("a.jpg"), _store("b.jpg", b"\xff\xd8\xff\xe0other")
    sig_a = storage.image_url(a).split("?", 1)[1]
    assert client.get(f"/uploads/{b}?{sig_a}").status_code == 403


def test_paths_cannot_leave_the_upload_folder(client, tmp_path):
    secret = tmp_path / "secret.txt"
    secret.write_text("private")
    rel = "../secret.txt"
    exp = int(time.time()) + 60
    # even with a (self-made) valid signature the resolved path must stay inside the upload folder
    assert storage.safe_path(rel) is None
    assert client.get(f"/uploads/{rel}?exp={exp}&sig={storage._signature(rel, exp)}").status_code in (403, 404)
    assert os.path.isfile(secret)


def test_missing_file_with_valid_signature_is_404(client):
    assert client.get(storage.image_url("evidence/none/nothing.jpg")).status_code == 404


def test_every_response_carries_the_security_headers(client):
    r = client.get("/health")
    assert r.headers["x-content-type-options"] == "nosniff" and r.headers["x-frame-options"] == "DENY"
    assert r.headers["referrer-policy"] == "no-referrer"


def test_stored_evidence_links_are_signed_again_when_a_check_is_read(client, signup, override_db):
    """The signed links saved inside a check expire; reading the check must hand out fresh ones."""
    import asyncio
    import time
    headers = signup()
    uid = client.get("/api/auth/me", headers=headers).json()["id"]
    rel = _store("overlay.jpg")
    old = f"/uploads/{rel}?exp={int(time.time()) - 3600}&sig=stale"
    asyncio.run(override_db.checks.insert_one({
        "id": "chk1", "user_id": uid, "created_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc),
        "filename": "s.jpg", "image_path": rel, "phash": "0" * 16, "results": [],
        "gate": {"claims": [], "candidates": [], "evidence_urls": {"overlay": old}, "evidence_urls_by_work": {"w1": {"overlay": old}}}}))
    body = client.get("/api/checks/chk1", headers=headers).json()
    url = body["gate"]["evidence_urls"]["overlay"]
    assert "stale" not in url and client.get(url).status_code == 200
    assert client.get(body["gate"]["evidence_urls_by_work"]["w1"]["overlay"]).status_code == 200


def test_stored_work_thumbnails_in_check_results_are_signed_again(client, signup, override_db):
    import asyncio
    import datetime
    import time
    headers = signup()
    uid = client.get("/api/auth/me", headers=headers).json()["id"]
    rel = _store("work.jpg")
    old = f"/uploads/{rel}?exp={int(time.time()) - 3600}&sig=stale"
    asyncio.run(override_db.checks.insert_one({
        "id": "chk2", "user_id": uid, "created_at": datetime.datetime.now(datetime.timezone.utc), "filename": "s.jpg", "image_path": rel,
        "phash": "0" * 16, "results": [{"work_id": "w1", "title": "t", "verdict": "no_match", "confidence": 0, "image_url": old}], "gate": None}))
    url = client.get("/api/checks/chk2", headers=headers).json()["results"][0]["image_url"]
    assert "stale" not in url and client.get(url).status_code == 200
