# Ayin (עין)

Hebrew typeface with an eye in every letter. Straight, even strokes; the structure of each
letter and the place of its eye come from hand-drawn notebook letters.

- `fonts/AyinSolid.ttf` – filled · `fonts/AyinLine.ttf` – outlined (`.woff2` versions for web)
- `specimen.png` – overview · `web/index.html` – phone page that turns text into an image
- `sources/ayin.py` – builds the fonts · `sources/web.py` – builds the page from `web.src.html`

Contains א–ת, final forms, digits, basic punctuation.

`fonts/Tzir*` is the first version, traced from the notebook with a round joint instead of the
eye (`sources/letters.py`, `sources/build.py`).

Build: `pip install fonttools skia-pathops brotli && python3 sources/ayin.py && python3 sources/web.py`
