# Booth stamp

Ladle Knight rubber stamp for expos: 60 × 40 mm, 600 dpi, one ink. The town from the title screen is on the left, the app icon and title on the right.

- `captown.cjs`: captures the title-screen town on a flat magenta sky (no moon, clouds, birds or glow) → `town_raw.png`
- `captitle.cjs`: captures the title wordmark (`makeTitleArt`) → `titleart-hans.png`, `titleart-en.png`
- `townink.py`: turns the town into one ink (flat colour regions, outlines, halftone by tone)
- `icon_part.py`: the app icon traced as line art
- `mkstamp.py out.png [r,g,b]`: renders the stamp (takes about 2 min); `stamp.png` is the current render

Set `PLAYWRIGHT` to a playwright module path if it is not installed locally.
