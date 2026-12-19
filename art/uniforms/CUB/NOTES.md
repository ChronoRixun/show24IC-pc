# Cuba uniform studies

**A · Coastline** pairs a warm white home shirt with a deep blue road shirt. Royal shoulder panels lead into narrow red sleeve trim. The chest lettering splits between U and B around the button line. Both caps and both helmet styles carry the Cuba shield.

**B · Crosswind** uses a rising diagonal band, slanted white lettering, navy sleeves and a red bill. The road shirt is red. Only A is in the offline build.

## Artwork and licensing

The garment artwork, Island Cut letterforms, digits, punctuation and accent shapes are original polygon drawings in [cuba_art.py](../../../tools/profile/edition-dev/cuba_art.py). The glyph atlases are separate from the shirts so the game can draw different player names and numbers. The original [shield](../../emblems/0-CUB-512.png) includes the team's code in DejaVu Sans Condensed Bold. Its permissive [license and notices](../../../LICENSE-DejaVu.txt) accompany the project. No font file is needed to draw either uniform.

The garment color maps use alpha as a material mask. Inspect RGB separately to see painted panels. The lettering atlases use alpha for coverage. The two-channel helmet lettering normals use neutral XY and zero Z and alpha. Other neutral normals carry XYZ and zero alpha. Roughness maps use a single value throughout. The separate palette is preserved in the local build.

## Reproduction

From the repository root, set the game argument to an original 1.00 installation and the encoder argument to the approved local executable. Drawing requires the same raster library as the emblem sources, version 12.3.0. The maintainer encoder verifies its SHA-256 before use. Only authored images are passed to it.

```text
python -B tools/profile/edition-dev/cuba_art.py --out art/uniforms/CUB
python -B tools/profile/edition-dev/encode_cuba.py --game <game> --encoder <encoder>
python -I -B tools/profile/edition/uniforms/build_cuba.py --game <game> --out <separate-output>
```

The last command uses the standard library, the standalone uniforms folder and the parent edition/texbank.py. It verifies the six original banks and two catalogues against base.json before making changes in memory. Art files contain compressed, pre-tiled authored pixels indexed by SHA-256. The two changed catalogues and reconstructed banks belong in local output only. The edition builder uses the same artwork with the full 16-team catalogues.

For disc-backed tests, set SHOW24_BASE to the game root and run `python -B -m unittest discover -s tools/profile/edition-dev -p test_uniforms.py -v`.
