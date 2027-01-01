# The scroll version of folkestad.design, round 3

Lives at `/scroll2/` (English) and `/scroll2/no/` (Norwegian), next to round 2 at `/scroll/`.
Both pages carry `noindex`, are not in the sitemap, and nothing links to them.

`build.py` reads the live front pages (`/index.html`, `/no/index.html`) and writes these two. It never changes them.
Words, prices and the sections that are not named below come from the live page.

## The idea

**The full stop is a tin of paint, and the type gets its coat.**
Large lines are thin until something paints them: the tin that lands, the screen that opens, the roller, the step you have come to.
One gesture (a notch, an arrow key, a swipe) is one step.

| Part | What it does |
|---|---|
| First screen | One tin on clean cloth. It is put down, and "Fresh paint" goes from thin to bold. Then the screen is cut through the paint and opens onto the offer |
| Roller | "New coat." gets bolder as far as the roller has come. On a computer you can move the roller |
| No two alike. | Every letter turns into the typeface of another site |
| The work | Six sites. Four stand behind a phone that plays a film of the real page. Two (Ebbmark, Sixty Micron) fill the screen with their own scene, and a number runs along |
| Send. See. Own. | The step that counts is large, the other two wait. The first one has a field as large as a headline |
| Any questions? | One screen. The dot of the question mark is the full stop |
| Price | The full stop after "Full stop" grows and becomes the floor of the last screen |

Blur is only used on headings that come or go. Nothing else is blurred, since many blurred words at once stopped the WebKit test page in round 2.

## Build

```bash
export SITE=/path/to/folkestad-design
python3 scroll2/_build/build.py --min        # both pages. Without --min the script in the page can be read
```

- `src/scroll2.js` is the page's script. `src/scroll2.css` comes after the live page's own styles, so **check a new class name against the live page first** (`.rn`, `.end`, `.lt`, `.fr` are taken, and a clash shows up somewhere else).
- If the live page changes so much that a part is not found, `build.py` stops and says which. It never writes half a page.

Only when something in them changes:

| Script | Makes |
|---|---|
| `tin.py` | The open tin (Blender). See the last lines for how it was called |
| `lid.py` | The closed tin of the last screen, without the pale rings round its foot |
| `places.py` | The places behind the phone, before and after their coat |
| `scenes.py` | The two full-screen scenes, and `numbers.json` |
| `films.py` | The films in the phone: Pinkyard and Nightbake. ESE and Verminord use the ones from `assets/scroll/` |
| `fonts.py` | The typefaces of the sites, cut down to the letters that are used |

## The invented companies

`/scroll2/ebbmark/`, `/nightbake/`, `/pinkyard/` and `/sixtymicron/` are sample designs for companies that do not exist.
The names were looked up in Companies House on 1 January 2027: no company has them. Addresses end in `.example`, phone numbers are from the range set aside for drama (01632 960xxx).
Every page says so at the top, and carries `noindex`.

## Check

```bash
python3 scroll2/_build/t/walk.py                                    # uses both pages like a visitor: wheel, finger, menu, form, keyboard, films
python3 scroll2/_build/t/nojs.py /scroll2/ out.png 1440 900 0       # without scripts
xvfb-run -s "-screen 0 1600x1100x24" python3 scroll2/_build/t/webkit.py /scroll2/ out.png 393 659    # the engine of Safari (apt install webkit2gtk-driver xvfb)
python3 scroll2/_build/shots.py /scroll2/ out.png phone 0 300 '#reel:.467' '.how:.5'                 # exact moments. calm and calmd: motion off
```

## Make it the front page, or remove it

- **Front page:** in a pull request of its own. Copy `scroll2/index.html` over `index.html` and `scroll2/no/index.html` over `no/index.html`. In both: take out `noindex`, put back the `hreflang` links and the JSON-LD block from the old page, and point the wordmark and the language links at `/` and `/no/`. Keep the old pages in a folder first.
- **Remove:** delete `scroll2/` and `assets/scroll2/`. Nothing else uses them.
