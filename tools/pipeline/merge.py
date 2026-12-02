"""Merge per-page JSONL into one book JSON. usage: merge.py ID NAME SOURCE dir first last out.json [pagenum_offset]"""
import json, sys, os, unicodedata
sys.path.insert(0, "/home/user/hiligaynon-bible/tools")
from versification import EXPECTED
bid, name, src, d, a, b, out = sys.argv[1:8]
chapters, notes, unc, heads = {}, [], [], {}
SKIP = {int(x) for x in os.environ.get("SKIP", "").split(",") if x}   # duplicate scans
for p in range(int(a), int(b) + 1):
    if p in SKIP: continue
    f = f"{d}/{p:04d}.jsonl"
    if not os.path.exists(f): print("MISSING page", p); continue
    objs = []
    for line in open(f, encoding="utf-8"):
        line = line.strip()
        if not line: continue
        try: objs.append(json.loads(line))
        except Exception as e: print("bad json", p, line[:80])
    marks = [i for i, o in enumerate(objs) if "book" in o]
    if p == int(a) and marks: objs = objs[marks[-1] + 1:]          # book starts mid-page
    elif p == int(b) and marks: objs = objs[:marks[0]] + [o for o in objs if "page" in o]   # next book starts on last page
    for o in objs:
        if "page" in o: unc += [f"p{p}: {u}" for u in o.get("uncertain", [])]; continue
        if "book" in o: continue
        if "fn" in o: notes.append(o); continue
        c, v = o.get("c"), o.get("v")
        if "h" in o: heads[(c, v)] = o["h"]; continue
        if "t" not in o: continue
        t = unicodedata.normalize("NFC", o["t"].replace("ĝ", "g\u0303").replace("Ĝ", "G\u0303"))
        ch = chapters.setdefault(c, {})
        if v in ch and not o.get("cont"):
            print(f"WARN {c}:{v} appears again on page {p} without cont (duplicate scan?)")
        if v in ch and t in ch[v]["t"]:
            continue
        if v in ch:
            prev = ch[v]["t"]
            if prev.endswith("-") and t[:1].islower():
                ch[v]["t"] = prev[:-1] + "\u2063" + t   # page-break split; resolved below
            elif prev.endswith("-</i>") and t.startswith("<i>") and t[3:4].islower():
                ch[v]["t"] = prev[:-5] + "\u2063" + t[3:]   # italic word split
            else:
                ch[v]["t"] = prev + " " + t
        else:
            ch[v] = {"v": v, "t": t, "p": p}
# Resolve words split across a page break: keep the hyphen only when the hyphenated
# form is attested elsewhere in the book or the second part is an enclitic pronoun.
import re
alltext = " ".join(x["t"] for c in chapters.values() for x in c.values())
ENCL = {"kamo", "ninyo", "ka", "kita", "kami", "ta", "mo", "ko", "an", "on"}
def resolve(m):
    a, b = m.group(1), m.group(2)
    if len(a) <= 3 and len(b) > len(a) and b.lower().startswith(a.lower()):
        return b                     # next page repeats the whole word
    cnt = lambda w: len(re.findall(r"(?<![\w-])" + re.escape(w) + r"(?![\w-])", alltext, re.I))
    if cnt(a + b) > cnt(a + "-" + b):
        return a + b                 # joined form is the usual spelling in this book
    if b.lower() in ENCL or a.lower().endswith(b.lower()) or re.search(r"\b" + re.escape(a + "-" + b) + r"\b", alltext):
        return a + "-" + b
    return a + b
for c in chapters.values():
    for x in c.values():
        x["t"] = re.sub(r"(\w+)\u2063(\w+)", resolve, x["t"])
exp = EXPECTED.get(bid)
report = []
res = []
for c in sorted(chapters):
    vs = [chapters[c][v] for v in sorted(chapters[c])]
    for x in vs:
        if (c, x["v"]) in heads: x["h"] = heads[(c, x["v"])]
    nums = [x["v"] for x in vs]
    e = exp[c - 1] if exp and c - 1 < len(exp) else None
    miss = [n for n in range(1, max(nums + [e or 0]) + 1) if n not in nums]
    if miss or (e and max(nums) != e): report.append(f"{bid} {c}: last {max(nums)} expected {e} missing {miss}")
    res.append({"c": c, "verses": [{k: x[k] for k in ("v", "t", "h") if k in x} for x in vs],
                "status": "transcribed", "pages": sorted({x["p"] for x in vs})})
if exp and len(res) != len(exp): report.append(f"{bid}: {len(res)} chapters, expected {len(exp)}")
json.dump({"id": bid, "name": name, "source": src, "chapters": res, "notes": notes, "uncertain": unc},
          open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{bid}: {len(res)} ch, {sum(len(c['verses']) for c in res)} verses, {len(unc)} uncertain")
print("\n".join(report) or "verse counts OK")
