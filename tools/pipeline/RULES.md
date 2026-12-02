# Transcription rules: Lund/Manikan Hiligaynon Bible

You are transcribing scanned pages of an old Hiligaynon Bible into exact text. The owner wants the text EXACTLY AS PRINTED. Do not modernise, correct or harmonise spelling. Only the page image is authoritative.

## Inputs for each page N (4-digit, e.g. 0012)
- Old Testament (1912, two columns): `NNNN_head.png` (running head, shows chapter.verse), then reading order `NNNN_L1.png`, `NNNN_L2.png` (left column top, bottom), `NNNN_R1.png`, `NNNN_R2.png` (right column top, bottom).
- New Testament (Jaro edition, one column): `NNNN_1.png` (top half), `NNNN_2.png` (bottom half).
- `NNNN_ocr.txt`: the scanner's machine text. It is full of errors and drops all accents. Use it ONLY to help with a smudged word; never copy from it blindly.
Read every image with the Read tool. Read them in order.

## What to type
- Every letter as printed, including accents: á é í ó ú, â ê î ô û, à è ì ò ù, ñ, ü.
- The tilde/bar printed over g (in ng̃a, mg̃a, lang̃it, pang̃anay): type `g̃` = letter g followed by the combining tilde U+0303. Only where it is printed; some words have plain "ng".
- Keep the printer's spellings even when they look wrong (e.g. "Iehoba" with I, "nagatag", "kadagataan"). Do not "fix" them. Old type uses I for J in the Old Testament: type what you see.
- The first word of a chapter is in capitals/small caps (KAG, APANG, SA): type it in normal case ("Kag", "Apang", "Sa"); keep a proper name capitalised.
- Words printed in italics: wrap in `<i>…</i>`.
- Quotes and marks as printed: “ ” in the Old Testament, « » in the New Testament, ¿ ¡ where printed.
- Put no space before ; : ? ! (the print uses thin spaces there). One space between words.
- Hyphen at the END of a printed line: if it only splits a word across lines, join the word ("kaha-/waan" -> "kahawaan"). Keep it if it is a real hyphen: glottal-stop hyphens (gab-i, bito-on, Gino-o, panag-on, nag-abut, kit-an, tul-id), pronoun/enclitic hyphens (-kamo, -ninyo, -ka, -kita), and any word you see hyphenated mid-line elsewhere. If unsure, keep the hyphen and list the word under "uncertain".
- Skip: running heads, page numbers, column rules, specks, library stamps, catchwords.
- Footnote markers in the verse (*, †, (*)) stay in the verse text as printed; the footnote itself goes in its own line (see below).

## Output: one JSON Lines file per page
Write `OUTDIR/NNNN.jsonl`, one JSON object per line, in reading order:
- `{"book":"GENESIS"}` only when a book title starts on this page (use the printed title words).
- `{"h":"heading text","c":2,"v":1}` an italic summary/section heading printed before verse c:v (the heading text itself without <i>).
- `{"c":2,"v":1,"t":"verse text"}` a verse. c = chapter, v = verse number as printed. Chapter numbers are the big numeral (OT: drop numeral beside the first verse; NT: a centred numeral line). The first verse of a chapter has no small verse number; it is v 1.
- If the page STARTS in the middle of a verse that began on the previous page, the first line is `{"c":C,"v":V,"t":"rest of the text","cont":true}` (use the running head / next verse numbers to know C and V).
- `{"fn":"footnote text","c":3,"v":20}` a footnote, attached to the verse whose marker it explains.
- Last line: `{"page":"NNNN","uncertain":["word or place you could not read for sure", ...]}` (empty list if none).

Make sure verse numbers run in order without gaps. If a number is hard to read, the order tells you what it must be.

Write the files with the Write tool. Do not write anywhere else. When finished, reply with one line per page: page, first and last c:v, and the number of uncertain items.
