# The scroll version of folkestad.design

A side project. It lives at `/scroll/` (English) and `/scroll/no/` (Norwegian).
Both pages carry `noindex` and are not in the sitemap. Nothing on the live site links to them.

The live front pages (`/index.html` and `/no/index.html`) are never changed by anything in this folder.
`build.py` reads them and writes the two scroll pages, so words, prices and pictures always come from the live page.

## What is different from the live front page

1. **The first screen splits in two** along its middle and opens onto the offer: "First coat free." with the address field.
   One notch of a mouse wheel (or one swipe) opens it, one back shuts it.
2. **The work goes by sideways** behind one phone. Each site has its own coloured panel, and the phone plays a short film of the real page.
   On a phone screen the text is on top and the phone stands at the bottom.
3. **What gets covered sinks and goes darker**, so each section lands on top of the one before like a sheet.

Everything else (the roller table, the steel wall, Send / See / Own, the questions, the price, the end) is the live page's own code.

## Build

```bash
SITE=/path/to/folkestad-design python3 scroll/_build/build.py --min
```

- `src/scroll.js` is the live page's script with the three changes above. `src/scroll.css` is added after the live page's own styles.
- `--min` needs Node (it runs `terser`). Leave it out to get a readable script in the page.
- If the live page's markup changes, `build.py` stops with the pattern it could not find. It never writes a half-built page.

## Films in the phone

```bash
SITE=/path/to/folkestad-design python3 scroll/_build/films.py            # all six
SITE=/path/to/folkestad-design python3 scroll/_build/films.py pellaby    # one
```

Writes `assets/scroll/f-<name>.mp4` (H.264), `.av1.mp4`, `.webp` and `.avif` (the first picture).
ESE, Pellaby and Brackling are recorded from their pages in this repo. Verminord is drawn with the process animation the front page already had (`assets/ny3/prosess-*.js`).
Needs Playwright with Chrome, and ffmpeg with libx264 and libsvtav1.
The page asks for the AV1 film only where the device plays it in hardware. Everywhere else it takes the H.264 one.

## Check

```bash
export SITE=/path/to/folkestad-design
python3 scroll/_build/t/wheel.py /scroll/      # wheel steps through the panels, the button, the form, keyboard
python3 scroll/_build/t/hero.py /scroll/       # one notch opens the first screen, one shuts it
python3 scroll/_build/t/sink.py /scroll/       # resize while a stage is sunk: the phone's screens still fit
python3 scroll/_build/t/nav.py /scroll/ 393 659 1   # header links, anchors, the form's messages
python3 scroll/_build/t/handset.py /scroll/ 5  # the phone's body is drawn right after a jump
python3 scroll/_build/t/films.py /scroll/ 393 659 1  # no film is fetched before the work is in sight, one plays at a time
python3 scroll/_build/t/cover.py /scroll/ 390 844 1  # where the gate reports text on text across two sections: is the lower text really in sight?
python3 scroll/_build/t/nojs.py /scroll/ out.png 393 659 1   # the page without scripts
python3 scroll/_build/shots.py /scroll/ out.png phone 0 300 791 '#reel:0.3033'   # exact moments as pictures
```

## Make it the front page, or remove it

- **Make it the front page:** do it in a pull request of its own. Copy `scroll/index.html` over `index.html` and `scroll/no/index.html` over `no/index.html`, then in both:
  take `<meta name="robots" content="noindex">` out, put the `hreflang` links and the JSON-LD block back from the old page, and point the wordmark and the language links at `/` and `/no/`.
  Keep the old pages somewhere (for example `/ny4/`) first, so it can be undone with one copy.
- **Remove it:** delete `scroll/` and `assets/scroll/`. Nothing else uses them.
