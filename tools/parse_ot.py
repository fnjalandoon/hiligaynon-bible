"""Parse the 1912 Old Testament (Internet Archive EPUB, ABBYY OCR) into book/chapter/verse JSON.

usage: python3 -I parse_ot.py <unzipped-epub-OEBPS-dir> <book-key> <start-regex> <end-regex> <running-head> <out.json>
"""
import glob, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (fix_j_names, fix_inverted_question, tidy, word_counts,
                    join_broken_hyphens, ocr_int)
from versification import EXPECTED

oebps, key, start_re, end_re, head, out = sys.argv[1:7]

lines = []
for f in sorted(glob.glob(os.path.join(oebps, "part*.html"))):
    for m in re.finditer(r"<p>(.*?)</p>", open(f, encoding="utf-8").read(), re.S):
        t = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
        if t:
            lines.append(t)

s = next(i for i, l in enumerate(lines) if re.search(start_re, l))
e = next((i for i, l in enumerate(lines[s + 1:], s + 1) if re.search(end_re, l)), len(lines))
book = lines[s:e]
counts = word_counts(lines)

head_re = re.compile(r"^\W*" + re.escape(head.rstrip(".")) + r"\W*$", re.I)
range_re = re.compile(r"^[\dIlO|]{1,3}\s*[.,]\s*[\dIlO|]{1,3}\s*[.,]?$")   # running head "2.8."
foot_re = re.compile(r"^[\*t†‡§]\s")
verse_re = re.compile(r"^[-.'\s]*([0-9IlO|]{1,3})\s+(\S.*)$")
# chapter opening: optional (mis-read) chapter numeral, then a word in small caps: "KAG nahuman", "ISA ginsuguran", "3 APANG"
chap_re = re.compile(r"^[-.'\s]*([0-9IlO|]{0,3})\s*([A-ZÁÉÍÓÚÑ]{2,})(\s+[a-záéíóúñ\"«¿].*)$")

expected = EXPECTED[key]
ROMAN = re.compile(r"^[IVXL]+$")

def chapter_opening(l):
    """Chapter openings: [garbled big numeral] WORD-IN-SMALL-CAPS lowercase text..."""
    toks = l.split()
    for i, t in enumerate(toks[:3]):
        w = re.sub(r"[^A-Za-z]", "", t)
        if len(w) >= 2 and w.isupper() and w == t.strip(",;:") and not ROMAN.match(w) \
                and i + 1 < len(toks) and re.match(r"[a-z\"«¿]|[A-Z][a-z]", toks[i + 1]) \
                and all(len(x) <= 3 and not re.search(r"[a-z]{2}", x) for x in toks[:i]):
            if i == 0 and w[0] in "Il" and w[1:] in ("SA", "KAG", "APANG", "BUSA", "NIYAN", "INI"):
                w = w[1:]          # "ISA" = numeral 1 glued to "SA"
            rest = " ".join(toks[i + 1:])
            return w, rest
    return None

chapters, notes = [], []
cur = None           # current verse dict
pending = []         # non-verse lines waiting to be classified
heading_for_next = None
title_done = False

def flush_pending(starting_new_unit):
    """Decide whether buffered lines are a section heading or the tail of the current verse."""
    global pending, heading_for_next
    if not pending:
        return
    prev_done = cur is None or re.search(r"[.?!:;\"»']\s*$", cur["t"])
    if starting_new_unit and prev_done and pending[0][:1].isupper():
        heading_for_next = " ".join(pending)
    elif cur is not None:
        cur["t"] += " " + " ".join(pending)
    pending = []

def new_verse(n, text):
    global cur, heading_for_next
    cur = {"v": n, "t": text}
    if heading_for_next:
        cur["h"] = heading_for_next
        heading_for_next = None
    chapters[-1].append(cur)

for raw in book:
    l = raw.strip()
    if not title_done:
        # title block lasts until the first chapter opening
        m = chap_re.match(l)
        if not m:
            continue
        title_done = True
    if head_re.match(l) or range_re.match(l):
        continue
    if foot_re.match(l):
        notes.append({"after": f"{len(chapters)}:{cur['v'] if cur else 0}", "t": l})
        continue
    co = chapter_opening(l)
    if co:
        word, rest = co
        flush_pending(True)
        chapters.append([])
        new_verse(1, word.capitalize() + " " + rest)
        continue
    m = verse_re.match(l)
    if m and chapters:
        n = ocr_int(m.group(1))
        want = cur["v"] + 1 if cur else 1
        if n is not None and n in (2, 3) and cur and cur["v"] >= 8 and pending:
            # chapter opening line was not recognised; its text is the last buffered line(s)
            first = pending.pop()
            flush_pending(True)
            chapters.append([])
            new_verse(1, re.sub(r"^\W*\S{0,3}\s+(?=[A-Z])", "", first) if not first[:1].isalpha() else first)
            new_verse(n, m.group(2))
            continue
        if n is not None and want <= n <= want + 2:
            flush_pending(True)
            new_verse(n, m.group(2))
            continue
        if n is None and m.group(1) in ("II", "Il", "lI", "ll") and want == 11:
            flush_pending(True)
            new_verse(11, m.group(2))
            continue
    pending.append(l)
flush_pending(False)

counts_join = counts
report = []
for ci, ch in enumerate(chapters, 1):
    nums = [v["v"] for v in ch]
    exp = expected[ci - 1] if ci - 1 < len(expected) else None
    missing = [n for n in range(1, (exp or max(nums)) + 1) if n not in nums]
    if missing or (exp and max(nums) != exp):
        report.append(f"ch {ci}: got {len(nums)} verses (last {max(nums)}), expected {exp}, missing {missing}")
    for v in ch:
        t = v["t"]
        t = re.sub(r"(\w)-\s+(\w)", r"\1-\2", t)
        t = fix_j_names(t)
        t = fix_inverted_question(t)
        t = join_broken_hyphens(t, counts_join)
        t = tidy(t)
        v["t"] = t
        if "h" in v:
            v["h"] = tidy(fix_j_names(v["h"]))
if len(chapters) != len(expected):
    report.insert(0, f"chapters: got {len(chapters)}, expected {len(expected)}")

json.dump({"book": key, "source": "1912 Ang Daan nga Katipan (Internet Archive OCR)",
           "chapters": [{"c": i, "verses": ch} for i, ch in enumerate(chapters, 1)],
           "notes": notes}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{key}: {len(chapters)} chapters, {sum(len(c) for c in chapters)} verses")
print("\n".join(report) or "all chapters complete")
