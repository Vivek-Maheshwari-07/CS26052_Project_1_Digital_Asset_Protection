"""Download openly licensed photos from Wikimedia Commons for the Round 3 unseen-input stress test.

    python -m eval.stress.fetch_commons --out ../dataset_external/stress_src [--per-subject 6]

Several photos per subject on purpose: photos of the same landmark by different people are the hardest
"look-alike, but not a copy" decoys the gate can face. Writes images plus sources.csv (title, author, licence, url).
"""
import argparse
import csv
import json
import os
import re
import time
import urllib.parse
import urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = "gate-stress-test/1.0 (offline evaluation script)"

# subject id -> Commons search query. Mix of textured landmarks, low-texture scenes, people-free nature and artwork.
SUBJECTS = {
    "tajmahal": "Taj Mahal Agra",
    "eiffel": "Eiffel Tower Paris",
    "goldengate": "Golden Gate Bridge",
    "hawamahal": "Hawa Mahal Jaipur",
    "market": "vegetable market India",
    "beach": "sunset beach sea",
    "cat": "domestic cat portrait",
    "painting": "Raja Ravi Varma painting",
}
OK_LICENCE = re.compile(r"^(cc0|cc[- ]by|cc[- ]by[- ]sa|public domain|pd)", re.I)


def api(params):
    url = API + "?" + urllib.parse.urlencode({**params, "format": "json"})
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def search(query, limit=40):
    for attempt in range(8):
        data = _search_once(query, limit)
        if "query" in data or "error" not in data:
            return _parse(data)
        print(f"  {data['error'].get('code')}: retry {attempt + 1} in {6 * (attempt + 1)} s")
        time.sleep(6 * (attempt + 1))
    return []


def _search_once(query, limit):
    return api({
        "action": "query", "generator": "search", "gsrsearch": f"{query} filetype:bitmap", "gsrnamespace": 6,
        "gsrlimit": limit, "prop": "imageinfo", "iiprop": "url|size|mime|user|extmetadata", "iiurlwidth": 1600,
    })


def _parse(data):
    pages = sorted(data.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    out = []
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = meta.get("LicenseShortName", {}).get("value", "")
        if ii.get("mime") != "image/jpeg" or ii.get("width", 0) < 1600 or ii.get("height", 0) < 900:
            continue
        if not OK_LICENCE.match(lic.strip()):
            continue
        out.append({"title": p["title"], "user": ii.get("user", ""), "licence": lic,
                    "thumb": ii.get("thumburl"), "page": ii.get("descriptionurl")})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--per-subject", type=int, default=6)
    ap.add_argument("--max-per-author", type=int, default=3)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    src_csv = os.path.join(a.out, "sources.csv")
    known = {}
    if os.path.exists(src_csv):
        with open(src_csv, newline="", encoding="utf-8") as f:
            known = {r["file"]: r for r in csv.DictReader(f)}
    rows = []
    for sid, query in SUBJECTS.items():
        have = [r for r in known.values() if r["subject"] == sid]
        if len(have) >= a.per_subject:
            rows += [known[f] for f in sorted(known) if known[f]["subject"] == sid]
            print(f"{sid}: already have {len(have)}")
            continue
        picked, per_user = [], {}
        for c in search(query):
            if per_user.get(c["user"], 0) >= a.max_per_author:
                continue
            per_user[c["user"]] = per_user.get(c["user"], 0) + 1
            picked.append(c)
            if len(picked) == a.per_subject:
                break
        for i, c in enumerate(picked):
            name = f"{sid}_{i:02d}.jpg"
            dest = os.path.join(a.out, name)
            if not os.path.exists(dest):
                req = urllib.request.Request(c["thumb"], headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
                    f.write(r.read())
                time.sleep(0.5)
            rows.append({"file": name, "subject": sid, "title": c["title"], "author": c["user"],
                         "licence": c["licence"], "url": c["page"]})
        print(f"{sid}: {len(picked)} photos")
    with open(src_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} photos -> {a.out}")


if __name__ == "__main__":
    main()
