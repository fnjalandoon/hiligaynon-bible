"""Shared OCR cleanup helpers for the Lund/Manikan Hiligaynon Bible pipeline.

Rule: fix OCR misreadings only. Never modernise spelling; the text stays as printed.
"""
import re
from collections import Counter

# Proper names where OCR read a capital J as a lowercase l (old type "J" looks like "l").
J_NAMES = """lehoba lehoha lelioba leho luda lerusalem lakob lose losue lordan leremias loab
leroboam ludio losapat lonatan lehu loiada leriko losias loram loiakim lesreel lebusinhon
lohanan lesua lepte lob loas lakin lafet labal lubal loktan lokan lokse lered lisca
lesse loel lotam lehosapat leremoth lehiel ludea lesus""".split()
J_MAP = {w: "J" + w[1:] for w in J_NAMES}
J_MAP.update({"I" + w[1:]: "J" + w[1:] for w in J_NAMES})

SUBS = [
    (r"v/", "w"), (r"\\/", "w"),
    (r"j\^a\b", "ya"), (r"j'\^a", "ya"), (r"j\^o", "yo"), (r"j'\^", "y"),
    (r"(?<=\w)\^(?=\w)", ""),       # stray caret inside a word
    (r"(?<=\w)~(?=\w)", "-"),       # pag~abut -> pag-abut
    (r"<<", "«"), (r">>", "»"),
    (r"\s+([,;:.?!])", r"\1"),     # no space before punctuation
    (r"([«¿¡])\s+", r"\1"),
    (r"\s{2,}", " "),
]


def fix_j_names(text):
    text = re.sub(r"\s[\S]*[\^•■][\S]*(?=\s)", " ", " " + text + " ").strip()   # drop-cap bleed tokens
    return re.sub(r"\b([lI][a-z]+)\b", lambda m: J_MAP.get(m.group(1), m.group(1)), text)


def fix_inverted_question(text):
    """Spanish-style ¿ is printed before questions; OCR reads it as i, I, ^, &, g or fe."""
    # standalone token before a word: '" I Ano', ': i Diin'
    text = re.sub(r'(^|[\s"«:;,])[iI\^&]\s+(?=[A-Za-zÁÉÍÓÚáéíóú])', r"\1¿", text)
    # glued to the word: iAno, ^Diin, &Dili, feDili, gDiin (only before a capital)
    text = re.sub(r'(^|[\s"«:;,])(?:fe|[i\^&g4])(?=[A-ZÁÉÍÓÚ][a-záéíóú])', r"\1¿", text)
    return text


def tidy(text):
    text = text.replace("­", "")
    for pat, rep in SUBS:
        text = re.sub(pat, rep, text)
    return text.strip()


def word_counts(texts):
    c = Counter()
    for t in texts:
        c.update(re.findall(r"[A-Za-zÁÉÍÓÚáéíóúñÑ]+(?:-[A-Za-zÁÉÍÓÚáéíóúñÑ]+)*", t.lower()))
    return c


def join_broken_hyphens(text, counts):
    """'kahusay-an' style hyphens can be real (gab-i) or left over from a line break.
    Join only when the joined word is attested elsewhere more often than the hyphenated one."""
    def rep(m):
        a, b = m.group(1), m.group(2)
        hy, jo = f"{a}-{b}".lower(), f"{a}{b}".lower()
        if counts.get(jo, 0) > counts.get(hy, 0):
            return a + b
        return m.group(0)
    return re.sub(r"([A-Za-zÁÉÍÓÚáéíóúñ]+)-\s*([a-záéíóúñ]+)", rep, text)


OCR_DIGIT = str.maketrans({"I": "1", "l": "1", "|": "1", "O": "0", "o": "0", "S": "5", "Z": "2", "B": "8", "G": "6"})


def ocr_int(tok):
    t = tok.translate(OCR_DIGIT)
    return int(t) if t.isdigit() else None
