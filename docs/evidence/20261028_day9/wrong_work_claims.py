import json, collections
p = r"C:\Users\Anisha\Desktop\Aayush\24CS051\DigitalAsset\backend\eval\results_gate\20261028_platform\runs.jsonl"
recs = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
n = 0
for r in recs:
    g = r.get("gate") or {}
    for c in g.get("claims", []):
        if c["grade"] == "evidence" and c["work_id"] != r["original_id"]:
            n += 1
            print(r["file"], "->", c["work_id"], c["classification"], "true=", r["original_id"])
print("wrong-work evidence claims:", n)
# claim grade values seen
print(collections.Counter(c["grade"] for r in recs for c in (r.get("gate") or {}).get("claims", [])))
# Copydays: by variant code (last two digits of the file number)
cd = collections.defaultdict(lambda: [0, 0, 0])
for r in recs:
    if r["category"] != "copydays":
        continue
    code = r["file"].split("cd_")[1][4:6]
    cl = (r.get("gate") or {}).get("claims", [])
    ok = [c for c in cl if c["work_id"] == r["original_id"]]
    cd[code][0] += 1
    cd[code][1] += any(c["grade"] == "evidence" for c in ok)
    cd[code][2] += bool(ok)
for k in sorted(cd):
    print("copydays code", k, "n=%d tier1/evidence=%d any=%d" % tuple(cd[k]))
