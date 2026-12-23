# Tzir (ציר)

Hebrew typeface traced from hand-drawn notebook letters: arms joined by a round hub.

- `fonts/TzirLine.ttf` – outlined, as drawn · `fonts/TzirSolid.ttf` – filled (`.woff2` versions for web)
- `specimen.png` – overview
- `sources/letters.py` – digitised drawings · `sources/build.py` – rebuilds the fonts

Contains א–ת, final forms, basic punctuation. Final forms and punctuation were not in the
notebook; they are derived from the drawn arms. The drawn ח opened upwards; it is flipped here, and stylistic set
`ss01` gives the original.

Build: `pip install fonttools skia-pathops brotli && python3 sources/build.py`

`web/index.html` is a phone page that turns text into an image in the font
(source: `sources/web.src.html`, built by `python3 sources/web.py`).
