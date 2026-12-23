# Promo video & key visuals

Sources for the 63 s 16:9 60 fps promo (zh-Hans), the App Store poster shot, the key
visuals (1800×1000 / 3000×3000) and the logos.
Frames and rendered mp4/png are not committed.

Working dirs are hard-coded: scene pages in `/dev/shm/ladle/vid`, frames in
`/dev/shm/ladle/w`, poster in `/tmp/poster3`. Playwright is loaded from `/tmp/node_modules`.

## 16:9 promo (60 fps)
1. `python3 tools/promo/build_scenes.py`: builds index.html plus patches plus `scenes/<name>.js`
   (each scene is a frame-keyed timeline `T = {frame30: fn}` driven through `window.__auto`).
2. `node rec60i.cjs <scene> hans`: records at an iPad-landscape viewport (1024×768 @2×),
   clips the middle 16:9 band, steps virtual time at 1/60 s, and writes ev.json for the sfx.
3. Poster: render `poster/poster_w_hans.html` with `poster/pshotw.cjs`, then `python3 panimw.py hans`
   (push-in, fire, embers, icon shine).
4. `mkfx.py` / `music.py` / `sfx.py` (cwd `/dev/shm/ladle/w`, `PYTHONPATH=/dev/shm/ladle/vid`)
   build the audio.
5. `python3 composei.py hans`: cuts the clips, applies the elliptical vignette (`ell.py`),
   fades to dark, then fades in the poster, and forces the length to exactly 63 s.

## App Store poster (last screenshot)
No preview video in the store (dropped 2026-12-23). `poster/poster_store.html?lang=hans|hant|en&dev=iphone|ipad`
is rendered by `poster/pshot_store.cjs`; `tools/mkshots3.py` runs it and saves it as `iphone_9` / `ipad_9`.
`asc_newversion.py` / `asc_swap.py` delete any preview carried over to a new version.

## Key visuals
`poster/kv_wide2.html` (1800×1000) and `poster/kv_sq2.html` (1000×1000 @ DPR 3)
via `node poster/kvshot.cjs <file> <w> <h> <out>`.

## Logos
- `logo/mk_icon3.cjs`: app icon at 3× (variant `cut`) for the 3000 px game logo.
- `logo/card3.html` (solid #FFD0DE) / `logo/card2t.html` (transparent): studio card for 魔见二爪.
