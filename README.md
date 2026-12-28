# Film render

Side branch. It has nothing to do with the live site, which is served from `main`, and it never merges into it.

A push that changes `jobs.json` renders every job in it on GitHub's own machines, sixteen at a time (the account has twenty, shared with the branch `render-farm`).
Each job is one machine's share of a scroll film, about twenty minutes of it, or an object's hero pictures, in the light of `render/relight.py`.
Each job commits its finished pictures, in every size the pages use, to the branch `render-films-out` under `assets/3d/`, the same place they have on the site. That branch must exist.
A film that is tinted on the page (`profiles`) gets one brightness lift for all its parts: `"k": "1.3077"` in each of its jobs, measured once with `lift()` in `assets.py` on a small render of the whole film.

    python relight.py stair --wide 2048 --part 0/10     a tenth of the staircase film, 2048 pixels across
    LIGHT=1 BIG=2 SPP=48 python stills.py stair         its hero pictures at twice their usual size

Scripts: `render/` (Blender through `bpy`), then `assets.py` for the WebP sets. Everything is drawn from scratch: no stock models or textures.
