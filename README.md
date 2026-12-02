# Ang Biblia (1912), Hiligaynon

A web reader for the original Hiligaynon (Panayan) Bible translated by Eric Lund with Braulio Manikan and others:

- **Old Testament:** *La Santa Biblia: Ang Daan nga Katipan*, Sociedad Biblica Americana, Manila, 1912 (Internet Archive `lasantabibliaang00mani`).
- **New Testament:** *Ang Bag-ong Katipan sang Aton Gino-ong Jesucristo*, Misión Evangélica, Jaro, Panay (University of Chicago Library scan).

The text is kept exactly as printed: spelling, accents (á, â), the tilde over g in *ng̃* / *mg̃a*, italics, and section headings. Only scanning errors are corrected. The reader can show *ng̃* as plain *ng* as a display option; the stored text is never changed.

Both editions are in the public domain.

## Layout

- `site/` is the static web app (no build step). `site/data/books.json` lists the 66 books; `site/data/<ID>.json` holds each book's chapters and verses.
- `tools/` holds the text pipeline (OCR cleanup and parsing helpers).

Verse format: `{"v": 3, "t": "text", "h": "optional section heading before this verse"}`. `<i>…</i>` marks words printed in italics.

## Run locally

```
cd site && python3 -m http.server 8000
```

Then open http://localhost:8000.
