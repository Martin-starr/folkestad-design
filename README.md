# Film render

Side branch. It has nothing to do with the live site, which is served from `main`, and it never merges into it.

A push that changes `jobs.json` renders every job in it on GitHub's own machines, eight at a time (the other twelve are left to the branch `render-farm`).
Each job is one machine's share of a scroll film, or an object's hero pictures, in the light of `render/relight.py`.
The finished pictures, in every size the pages use, are committed to the branch `render-films-out` under `assets/3d/`, the same place they have on the site.

    python relight.py stair --wide 2048 --part 0/4      a quarter of the staircase film, 2048 pixels across
    LIGHT=1 BIG=2 SPP=48 python stills.py stair         its hero pictures at twice their usual size

Scripts: `render/` (Blender through `bpy`), then `assets.py` for the WebP sets. Everything is drawn from scratch: no stock models or textures.
