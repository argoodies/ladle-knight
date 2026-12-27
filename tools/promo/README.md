# Promo video & key visuals

Sources for the 61 s 16:9 60 fps promo (zh-Hans), the App Store poster shot, the key
visuals (1800×1000 / 3000×3000) and the logos.
Frames and rendered mp4/png are not committed.

Working dirs are hard-coded: scene pages in `/dev/shm/ladle/vid`, frames in
`/dev/shm/ladle/w`, poster in `/tmp/poster3`. Playwright is loaded from `/tmp/node_modules`.

## 16:9 promo (60 fps, about 61 s; 2026-12-23 version)
1. `python3 tools/promo/build_scenes.py`: builds index.html plus patches plus `scenes/<name>.js`
   (each scene is a frame-keyed timeline `T = {frame30: fn}` driven through `window.__auto`).
2. `node rec60i.cjs <scene> <from30> <to30> hans`: records at an iPad-landscape viewport (1024×768 @2×),
   clips the middle 16:9 band, steps virtual time at 1/60 s, and writes ev.json for the sfx.
   Ranges: town 9 120, stall2 15 235, bar2 8 125, lib2 8 68, alch2 20 290, towerin 20 145, fight1 15 120,
   fight1b 20 175, fight1s 90 150, fight2 30 100, fight2b 62 340 (logs `LEAVE 217`), jungle 10 190 (cold open).
3. Poster: `python3 tools/promo/poster/mkbg.py` re-renders the background `poster/crop_tall3_hd.png` from the current game
   (the jungle pillar of fire, same framing, no HUD); copy `poster/` to `/tmp/poster3`, render `poster_w_hans.html` with
   `pshotw.cjs`, then `python3 panimw.py hans`. The key visuals and the store poster use the same background.
4. `python3 composef.py hans` (cwd `/dev/shm/ladle/w`): quiet scenes dip to black between them, fights
   cross-fade, fight2b walks off into the dark, then the poster; writes pf_hans.mp4, marks.json, clips.json.
5. `PYTHONPATH=tools/promo python3 mkfx.py; python3 music.py` (same cwd): effects from each clip's ev.json, score.
6. Mux pf_hans.mp4 + music.wav, then `python3 intro.py <promo.mp4> <out.mp4>`: the 2.5 s cold open (the chef
   with his ladle before the pillar of fire, only the fire's sound), fading to black into the promo.
`composei.py` is the older 63 s cut (cross-fades only; its marks sat one cross-fade early).

## App Store poster (not in the store)
No preview video in the store (dropped 2026-12-23), and the store keeps five screenshots (`tools/mkshots3.py`:
jungle fire pillar, ramen bowl, church, forge house, coffee house). The portrait poster `poster/poster_store.html?lang=hans|hant|en&dev=iphone|ipad`
can still be rendered by `node poster/pshot_store.cjs <outDir> <langs>`.
`asc_newversion.py` / `asc_swap.py` delete any preview carried over to a new version.

## Key visuals
`poster/kv_wide2.html` (1800×1000) and `poster/kv_sq2.html` (1000×1000 @ DPR 3)
via `node poster/kvshot.cjs <file> <w> <h> <out>`.

## Logos
- `logo/mk_icon3.cjs`: app icon at 3× (variant `cut`) for the 3000 px game logo.
- `logo/card3.html` (solid #FFD0DE) / `logo/card2t.html` (transparent): studio card for 魔见二爪.
