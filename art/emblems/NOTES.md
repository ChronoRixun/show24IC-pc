# International Classic emblems

The 16 shields follow roster ID order. Mexico has separate menu and field variants. Each uses a geometric upper field, a gold rim, and a high-contrast three-letter code. The 32 px version gives more room to the code and reduces details that would collapse on the pixel grid. The artwork uses flat colors adapted to the shield. Flag proportions and colors are approximate.

## Palette

The launcher card and thumbnail use forest green and gold around a grid of bright flag colors. The shields use forest `#062720`, gold `#FAC200`, light gold `#FFE989`, teal `#46CCC1`, ivory lettering `#FFF8E8`, and warm white flag fields `#FFFDF6`. Each 128 px tile uses the same full-bleed dark green background with teal corner accents.

## Font and regeneration

The codes use **DejaVu Sans Condensed Bold**, loaded from `C:/Windows/Fonts/DejaVuSansCondensed-Bold.ttf`. The family is distributed under permissive terms. See the repository's [DejaVu license](../../LICENSE-DejaVu.txt) for the Bitstream Vera license and the notices for public-domain DejaVu changes and imported glyphs. The font file stays local.

For repeatable rendering, the font used for these masters has SHA-256 `38098d0b8edd8430a0f53fb2831b5d36037563a998a620d3c87a4d7591766d20`. Run `generate.py` with its local raster library (version 12.3.0 was used). It reads the Windows font location by default. Pass `--font` with the path to the same font file on another system, or `--output` to render to a separate directory. The script writes 80 PNG masters, four additional field variants for Mexico and the contact sheet.

The 512, 256, 64 and 32 px masters have straight alpha and transparent margins. The 128 px tile is fully opaque. [The contact sheet](contact-sheet.png) uses the exported images at native size on light and dark backgrounds.

## Country artwork

| ID | Code | Upper field and size-specific treatment |
| --- | --- | --- |
| 0 | CUB | Five blue and white stripes, a red hoist triangle and an enlarged white star. |
| 1 | JPN | Centered crimson disc on warm white. |
| 2 | MEX | The stepped diamond on green identifies Mexico in the menu. The field variants retain the plain tricolor for the stadium and broadcast banks. |
| 3 | VEN | Equal yellow, blue and red bands and an arc of eight white stars. The 32 px arc uses three dots. The coat of arms is omitted. |
| 4 | DOM | Blue and red quadrants divided by a widened white cross. The coat of arms is omitted. |
| 5 | PUR | Five red and white stripes, a blue hoist triangle and an enlarged white star. |
| 6 | USA | Thirteen stripes and 50 stars at 128 px and up. At 64 px the canton has nine stars. At 32 px it has four dots and the field has seven stripes. |
| 7 | KOR | Red and blue taegeuk built from circular shapes with four sets of trigrams. At 32 px each set becomes one angled stroke. |
| 8 | TPE | Neutral blue field with light blue, white and red angular facets. Uses an original motif without a flag. |
| 9 | NED | Equal horizontal bands of red, white and blue. |
| 10 | ITA | Equal vertical bands of green, warm white and red fill the shield's upper field. |
| 11 | CAN | Red end bands and a geometric maple leaf. The 32 px silhouette uses fewer points. |
| 12 | AUS | Navy field, simplified Union Flag canton, Commonwealth Star and Southern Cross. The 32 px Commonwealth Star uses five points and three dots represent the Southern Cross. |
| 13 | PAN | Quartered field with enlarged stars in the two white squares. |
| 14 | COL | Yellow half-height band above quarter-height blue and red bands. |
| 15 | ISR | Blue stripes and a six-point star built from two outlined triangles. Thicker strokes preserve the star at 32 px. |
