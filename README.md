# Render farm

Side branch. It has nothing to do with the live site, which is served from `main`.

A push here renders every picture in `jobs.json` on GitHub's own machines, up to twenty at a time. The results land as artifacts on the run and disappear after five days.
Scripts: `render/` (Blender through `bpy`). Surfaces and skies: ambientCG and Poly Haven, both CC0, listed in `mats.txt`.
