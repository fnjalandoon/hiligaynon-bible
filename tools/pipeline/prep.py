"""Render page crops for transcription.
usage: python3 prep.py ot|nt first_page last_page outdir
OT: 1912 PDF, two columns -> each column split at a blank line near the middle (4 crops/page).
NT: DjVu, one column -> split at a blank line near the middle (2 crops/page).
Also writes the scanner's OCR text per page as a reference."""
import subprocess, sys, os
from PIL import Image, ImageOps
kind, a, b, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
PDF = "/mnt/project-files/Ang Daan nga Katipan - Lund.pdf"
DJVU = "/tmp/claude-0/-home-user/8c2d484c-54c7-5b7c-b0c8-ed157e680c30/scratchpad/bk.djvu"

def split_rows(im):
    g = ImageOps.invert(im.convert("L")); w, h = g.size
    rows = [sum(g.crop((0, y, w, y + 1)).get_flattened_data()) for y in range(h)]
    lo, hi = int(h * .38), int(h * .62)
    y = min(range(lo, hi), key=lambda r: sum(rows[r - 3:r + 4]))
    return [im.crop((0, 0, w, y + 2)), im.crop((0, y - 2, w, h))]

def trim(im):
    g = ImageOps.invert(im.convert("L")).point(lambda v: 255 if v > 90 else 0)
    bb = g.getbbox()
    if not bb: return im
    x0, y0, x1, y1 = bb
    return im.crop((max(0, x0 - 12), max(0, y0 - 12), min(im.width, x1 + 12), min(im.height, y1 + 12)))

for p in range(a, b + 1):
    n = f"{p:04d}"
    if kind == "ot":
        subprocess.run(["pdftoppm", "-f", str(p), "-l", str(p), "-r", "300", "-gray", "-png", PDF, f"{out}/raw{p}"], check=True)
        raw = [f for f in os.listdir(out) if f.startswith(f"raw{p}-")][0]
        im = Image.open(f"{out}/{raw}"); os.remove(f"{out}/{raw}")
        w, h = im.size
        head = trim(im.crop((0, 0, w, int(h * .07))))
        head.save(f"{out}/{n}_head.png")
        body = im.crop((0, int(h * .05), w, h))
        # gutter: the place near the middle whose two flanks carry the least ink (rule or not)
        g = ImageOps.invert(body.convert("L")).point(lambda v: 255 if v > 90 else 0)
        x0, x1 = int(w * .40), int(w * .60)
        colsum = [sum(g.crop((x, 0, x + 1, body.height)).get_flattened_data()) for x in range(x0, x1)]
        score = lambda i: sum(colsum[max(0, i - 14):max(0, i - 3)]) + sum(colsum[i + 4:i + 15])
        gx = x0 + min(range(15, len(colsum) - 15), key=score)
        cols = [trim(body.crop((0, 0, gx - 2, body.height))), trim(body.crop((gx + 3, 0, w, body.height)))]
        k = 0
        for ci, col in enumerate(cols):
            for part in split_rows(col):
                part.save(f"{out}/{n}_{'LR'[ci]}{k % 2 + 1}.png"); k += 1
        txt = subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), "-layout", PDF, "-"], capture_output=True, text=True).stdout
    else:
        subprocess.run(["ddjvu", "-format=pgm", f"-page={p}", DJVU, f"{out}/raw{p}.pgm"], check=True)
        im = trim(Image.open(f"{out}/raw{p}.pgm").convert("L")); os.remove(f"{out}/raw{p}.pgm")
        for i, part in enumerate(split_rows(im), 1):
            part.save(f"{out}/{n}_{i}.png")
        txt = subprocess.run(["djvutxt", f"--page={p}", DJVU], capture_output=True, text=True).stdout
    open(f"{out}/{n}_ocr.txt", "w").write(txt)
print("done", a, b)
