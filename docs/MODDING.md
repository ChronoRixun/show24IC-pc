# Modding International Classic

International Classic has its own **Mods** page in [The Show PC Launcher](https://github.com/ChronoRixun/show-pc-launcher). Packs work the same way as for MLB The Show 24, with
the differences on this page. The general pack format is in the launcher's [mod pack documentation](https://github.com/ChronoRixun/show-pc-launcher/blob/main/docs/mods.md).
Never put the game's own files, or files made from them, into a pack you share.

## The pack must name International Classic

`pack.json` must contain `"game": "show24intl"`. International Classic refuses packs without it and packs made for MLB The Show 24, and MLB The Show 24 refuses packs
made for International Classic. Add a pack as a ZIP or a folder, as on Show 24's Mods page.

```json
{
  "game": "show24intl",
  "name": "My International Classic pack",
  "version": "1.0"
}
```

## How packs are stacked

International Classic's own files come first. Your packs come after them, in the order shown on the Mods page, so a pack wins over International Classic where both
replace the same file. Removing or turning off the pack brings International Classic's version back. The page warns when a pack replaces files that International
Classic builds itself.

## The 16 teams

International Classic keeps Show 24's team slots and puts a country in each of the first 16. A pack that changes teams or rosters must use these slots.

| Team ID | Country | Code | Uniform folders |
|---:|---|---|---|
| 0 | Cuba | `CUB` | `PS4/UNIFORMS/AL/BAL/HOME`, `/AWAY` |
| 1 | Japan | `JPN` | `PS4/UNIFORMS/AL/BOS/HOME`, `/AWAY` |
| 2 | Mexico | `MEX` | `PS4/UNIFORMS/AL/NYY/HOME`, `/AWAY` |
| 3 | Venezuela | `VEN` | `PS4/UNIFORMS/AL/TB/HOME`, `/AWAY` |
| 4 | Dominican Republic | `DOM` | `PS4/UNIFORMS/AL/TOR/HOME`, `/AWAY` |
| 5 | Puerto Rico | `PUR` | `PS4/UNIFORMS/AL/CWS/HOME`, `/AWAY` |
| 6 | USA | `USA` | `PS4/UNIFORMS/AL/CLE/HOME`, `/AWAY` |
| 7 | Korea | `KOR` | `PS4/UNIFORMS/AL/DET/HOME`, `/AWAY` |
| 8 | Chinese Taipei | `TPE` | `PS4/UNIFORMS/AL/KC/HOME`, `/AWAY` |
| 9 | Netherlands | `NED` | `PS4/UNIFORMS/AL/MIN/HOME`, `/AWAY` |
| 10 | Italy | `ITA` | `PS4/UNIFORMS/AL/HOU/HOME`, `/AWAY` |
| 11 | Canada | `CAN` | `PS4/UNIFORMS/AL/LAA/HOME`, `/AWAY` |
| 12 | Australia | `AUS` | `PS4/UNIFORMS/AL/OAK/HOME`, `/AWAY` |
| 13 | Panama | `PAN` | `PS4/UNIFORMS/AL/SEA/HOME`, `/AWAY` |
| 14 | Colombia | `COL` | `PS4/UNIFORMS/AL/TEX/HOME`, `/AWAY` |
| 15 | Israel | `ISR` | `PS4/UNIFORMS/NL/ATL/HOME`, `/AWAY` |

## Files International Classic builds

These files are made on the player's PC from their own 1.00 files. A pack may replace them, but then that part of International Classic is gone.

**Rosters, players and names (11)**

- `FRONTEND/STATS/PLAYERS.BIN`
- `FRONTEND/STATS/PLAYER_AUDIO.BIN`
- `FRONTEND/STATS/ROSTER.DAT`
- `FRONTEND/STATS/ROSTERS.BIN`
- `FRONTEND/STATS/ROSTER_INJ.DAT`
- `FRONTEND/STATS/ROSTER_LIVE.DAT`
- `FRONTEND/STATS/ROSTER_MTO.DAT`
- `FRONTEND/STATS/STATS.BIN`
- `PS4/AUDIO/PA.CTL`
- `PS4/CHARACTERS/ASSETNAMES.CSV`
- `PS4/CHARACTERS/JZNAMEOVERRIDES.CSV`

**Shields, logos and scoreboards (29)**

- `PS4/STADIUMS/ATL/SCOREBOARD/ATL.TEX`
- `PS4/STADIUMS/CHW/SCOREBOARD/CHW.TEX`
- `PS4/STADIUMS/COMMON/SCOREBOARD/SCOREBOARDIMAGES.TEX`
- `PS4/STADIUMS/STL/SCOREBOARD/STL.TEX`
- `PS4/STADIUMS/TOR/SCOREBOARD/TOR.TEX`
- `PS4/UI/ART/TEXTURES/LOGO1.TEX`
- `PS4/UI/ART/TEXTURES/LOGO1.TEX_SMALL`
- `PS4/UI/ART/TEXTURES/LOGO2.TEX`
- `PS4/UI/ART/TEXTURES/LOGO2.TEX_SMALL`
- `PS4/UI/ART/TEXTURES/LOGO3.TEX`
- `PS4/UI/ART/TEXTURES/LOGO3.TEX_SMALL`
- `PS4/UI/ART/TEXTURES/LOGO4.TEX`
- `PS4/UI/ART/TEXTURES/LOGO4.TEX_SMALL`
- `PS4/UI/ART/TEXTURES/LOGO5.TEX`
- `PS4/UI/ART/TEXTURES/LOGO5.TEX_SMALL`
- `PS4/UI/ART/TEXTURES/LOGONORMALMAP3.TEX`
- `PS4/UI/ART/TEXTURES/LOGONORMALMAP3.TEX_SMALL`
- `PS4/UI/ART/TEXTURES/LOGONORMALMAP5.TEX`
- `PS4/UI/ART/TEXTURES/LOGONORMALMAP5.TEX_SMALL`
- `PS4/UI/GAME/GAME.TEX`
- `PS4/UI/GAME/GAME.TEX_SMALL`
- `PS4/UI/GAME/PRES/PRESOSDS1.TEX`
- `PS4/UI/GAME/PRES/PRESOSDS1.TEX_SMALL`
- `PS4/UI/GAME/PRES/PRESOSDS2.TEX`
- `PS4/UI/GAME/PRES/PRESOSDS2.TEX_SMALL`
- `PS4/UI/GAME/THEME1.TEX`
- `PS4/UI/GAME/THEME1.TEX_SMALL`
- `PS4/UI/GAME/THEME2.TEX`
- `PS4/UI/GAME/THEME2.TEX_SMALL`

**Uniforms (114)**: `UNIFORM.TEX`, `PANTS.TEX`, `CAPHELMET.TEX` and, where the club has one, `DECALS.TEX` in the folders in the table above, plus

- `FRONTEND/UNIFORMS/MLBUNIRULES.JSON`
- `FRONTEND/UNIFORMS/MLBUNIS.JSON`

## Rosters

International Classic plays offline. Exhibition reads `FRONTEND/STATS/PLAYERS.BIN` and `FRONTEND/STATS/ROSTERS.BIN`, and the related `ROSTER*.DAT` files, directly.
A roster pack must be made for these 16 teams, with each country in its slot above. A roster pack made for MLB The Show 24, or one that only replaces
`ROSTER_LIVE.DAT`, puts MLB players or the wrong lineups under the countries' names.

## Files a pack cannot change

The game always uses its own checked copies of these six files. Pack entries for them are skipped, and the Mods page says so. This includes the English menu text.

- `PS4/UI/FRONTEND/FRONTEND.PS4`
- `PS4/UI/FRONTEND/FRONTEND.LANG_EN`
- `PS4/UI/HELP/HELP-FE.PS4_EN`
- `PS4/UI/STATS/DYNAMICLOADINGSCREENS.LANG_EN`
- `PS4/UI/GAME/PRES/PRESOSDS1.PS4`
- `PS4/UI/GAME/PRES/PRESOSDS2.PS4`

The game program and its modules are not part of a pack either.

## Uniforms and shields

Our uniforms and shields are original designs, with no tournament, league, federation or maker marks. If your pack replaces them, you are responsible for what yours
show.
