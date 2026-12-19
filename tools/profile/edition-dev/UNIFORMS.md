# International uniforms

The edition builder creates all 32 kits alongside the rosters and shields. The player needs the edition directory, including its uniforms subdirectory, and an original 1.00 installation. It does not need the design repository, an art application or the offline geometry.

Run from the repository root. Use a separate output directory for game-derived files.

```text
python -I -S -B tools/profile/edition/uniforms/build_teams.py --game <base> --out <output>
```

The build checks every source hash before writing. It retains the original paths, texture identities and surface tables. Each team archive contains only compressed, tiled original pixel streams indexed by the SHA-256 of their unpacked bytes. Palette edits are applied to local copies. The 32 colors occupy four Morton tiles. The first slots supply kit colors and the lettering sheets carry the actual number fill and edge. Unidentified material slots and padding are retained. Cuba uses the Coastline design with revised chest spacing.

## Updating panels

Choose a design commit and one or more team codes. The following command refreshes one team and builds the player output. Omit the team argument to regenerate everything. Omit the output argument to prepare only the authored archives. Run the maintainer step only on the authorized art machine with the approved encoder and the original panel sources.

```text
python -B tools/profile/edition-dev/encode_teams.py --game <base> --designs . --commit <revision> --encoder <approved-executable> --team KOR --out <output>
```

The importer reads committed images directly, without running design code. A team that was not selected receives the new revision only when the full panel tree is identical. Otherwise its existing revision is recorded. A team archive is never shared between different countries. Keep teams/manifest.json with the matching archives. The Cuba proof and its own rebuild procedure remain in [the earlier notes](../../../art/uniforms/CUB/NOTES.md).

Each design provides nine panels per side. The short sleeves, chest, pants, cap, helmet variants and high socks use their supplied layouts. The stirrup panel covers both stirrup slots. Undershirts and long sleeves use the crown color. The matching jacket uses its own copy of the crown device. Player type comes from the supplied cells, with detached marks, punctuation and alternate lettering in the sampling lanes. Both helmets use the light road glyphs against the shell. The alternate digit banks are populated for both sides of Canada and the Netherlands home side. Sleeve ads are transparent, the ad selectors and additional logo decals are disabled, and replacement normals and roughness have no inherited designs.

The lettering in the fifteen design sets is original. The shield font license and notices are linked in [the emblem notes](../../../art/emblems/NOTES.md). No font files are needed for conversion.

## Validation

Set `SHOW24_BASE` to the original 1.00 game folder and run `python -B -m unittest discover -s tools/profile/edition-dev -v`. The optional birthplace test also needs `ROSTER_SOURCE` pointing to the roster wikitext. Offline fit geometry and game screenshots are excluded.
