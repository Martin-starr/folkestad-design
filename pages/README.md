# Five hand-built pages (30 December 2026)

Sources of /sureline/, /excel/, /gariebevan/, /surepowder/ and /morayblast/. The finished pages live on `main`. Nothing in this branch is ever merged there.

## How a page comes about
1. A scene script in `../render/` makes each picture as pairs: a **white** coat, a **black** coat, the **old** surface and an **id** picture. `farmuk.py jobs 1 '<regex>'`, then `push`, then `get ~/ren/full <run>`.
2. `pack.py <page> ~/ren/full` turns them into webp in every size (`~/site/<page>/`).
3. `build.py <page>` puts `gl.js` (paint), `tide.js` (sea) and the measured numbers into the html.
4. Look: `peek.py out.png /page/ 1440x900@2 '#section:.5'`, `strip.py` for a film strip, `black.py /page/` finds pictures that turn black under an opaque box.
5. `used.py <page>` lists files nobody asks for and letters the font lacks. Then the gate (`check.py`) and `og.py` for the share picture.

## Worth using again
- **Paint any colour live:** colour = black coat + (white coat − black coat) × RGB. One pair of pictures gives every RAL, true to the light. `Paint()` in `gl.js`. Options per picture: `alpha`, `free` (does not set the size), `near` (ids), `grey` (one channel, a third of the memory).
- **Words painted on a wall:** draw them on a canvas, multiply with the wall (Sureline, first screen).
- **A sea that rises and falls in a still picture:** `tide.js` puts the sea back into a picture taken at low water. It needs the camera (height, lens, horizon) and the pier as plain shapes (Moray).
- **Evening ending with lamps:** `dusk.py` turns the day picture into night, the lamps are SVG (Moray).
- **What is seen through a door:** `outside.py` (Garie).
- **A form as a sentence** (Moray), **seventy small drawings painted in rows** (Moray), **a measuring strip that follows the zoom** (Sure Powder).

## Traps
- A box with 100 % ground of its own over a live canvas leaves a black band. Use `#fffffffc`.
- The gate does not see two texts on top of each other when motion is off on a phone. Look at `CALM=1` with `phone`, and at 360 × 640.
- Pictures that belong together must all be new before packing, otherwise ghosts.
