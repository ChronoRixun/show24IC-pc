# International Classic for MLB The Show 24 on PC

**0.1.6 demo.** An unofficial edition of MLB The Show 24 (PS4, CUSA43942, version 1.00) for Windows PC, with 16 national teams in Exhibition.

You need your own copy of the game. This repository contains no game files.

## What is in the demo

- **16 teams:** Australia, Canada, Chinese Taipei, Colombia, Cuba, Dominican Republic, Israel, Italy, Japan, Korea, Mexico, Netherlands, Panama, Puerto Rico, USA and Venezuela.
- **416 players**, 26 per team. Names, positions and other facts come from public 2023 rosters. The ratings are our own and are not taken from any game or site. Faces are generic. Skin tones are read from your own game files where the game knows the player. For 15 others a short list of tone values comes with the edition, and everyone else gets the game's default tone.
- **Original team shields** in team select, on the score bug and on park scoreboards that use the shared artwork.
- **80 real managers and coaches**, five per team, from public 2023 rosters. Their faces are made up.
- **Home and away uniforms** for all 16 countries, built locally from your own game files.
- **Tournament (Beta version only).** Twelve countries, one cup: first round, quarterfinals, semifinals and final, with our own logos and our own cup. It's in the main menu under Play with Friends.
- **Offline Exhibition.** Your normal MLB The Show 24 setup, saves and mods are separate and stay as they are.

## Set up with the launcher

1. Have your own legally obtained copy of MLB The Show 24 for PS4, title ID `CUSA43942`, version 1.00, unpacked to a folder.
2. In [The Show PC Launcher](https://github.com/ChronoRixun/show-pc-launcher) 1.9.15-beta.3 or later (Beta update channel), open the International Classic tile and select the folder containing `eboot.bin`, `PS4/`, `sce_module/` and `sce_sys/`.
3. Press **Play**, then choose **Exhibition**.

The launcher builds the edition's files on your PC from your own game folder (about 206 MB, about 400 MB for the version with the tournament) and leaves that folder unchanged. The game shows a network error at the title screen. Press **OK**: this is expected offline.

## The tournament (Beta version): how to start your first game

1. In the main menu, open **Play with Friends**, choose **Tournament**, then **Start New** and **Use Current Rosters**. Tick your country in the list with **A (Cross)** and press **Menu (Options)** to go on. Press **A (Cross)** on the page with the settings, and the bracket opens.
2. Press **A (Cross)** on the bracket. A calendar opens. Move to the **first day that shows a time**, like 7:05. That's your next game: October 2, or October 7 or 8 if your country skips the first round. If the opponent isn't known yet, it says TBD instead of showing a flag.
   **If another team is shown, or you picked more than one country:** press **RT (R2)** in the calendar until the right team appears. **LT (L2)** goes back. The flag in the bottom right corner shows whose calendar it is.
3. Press **A (Cross)** on that day, on **Your team's game**, on the game itself, and on **Play Game**. Then move down to **OK** and confirm. The computer plays all games before that day.
4. Choose **Play Full Game**, move to your team's side with the D-pad, and go on with **A (Cross)**. On the page with the batting order, **Menu (Options)** takes you to the game.

Later, **Continue** brings you back to your tournament, and from there it's the same way: your next game is the next day that shows a time.

**Careful with "Sim Through Date" and "Sim Tournament":** with these the computer plays the games for you, your own included. "Sim Through Date" is also on **Y (Triangle)** in the calendar, and it doesn't ask first.

## Known limits

- Park signs and commentary still use MLB names. Some equipment retains club colors, and rear helmet numbers can be hard to read.
- Franchise, Road to the Show, March to October, Home Run Derby, Diamond Dynasty and online play are switched off. Their tiles are still visible.
- Practice opens, but only its team select has been tested.
- Two-way players are pitchers only. Generic portraits can repeat.
- The first start compiles shaders and takes longer.
- Only version 1.00 of the game works.

## Repository layout

- `engine/BASE` pins the public engine source and `engine/patches/` holds the edition's changes. `engine/build.sh` fetches, patches and builds it.
- `tools/profile/edition/` is what the launcher runs to build the edition's files. `tools/profile/edition-dev/` has the authoring tools and tests.
- `data/rosters/` has the rosters, their sources and the rating formula ([readable list](data/rosters/ROSTERS.md)).
- `art/emblems/` has the menu and field shields. `designs/` and `uniforms.py` contain the original panels and generator for 15 teams. Cuba uses [Coastline](art/uniforms/CUB/NOTES.md).

## Build the engine

Use Windows 10 or 11 (64-bit), Git and [MSYS2](https://www.msys2.org) with the CLANG64 toolchain. Install the packages listed under **Build** in the [pinned engine README](https://github.com/ChronoRixun/show24-pc/blob/7e9ba2d0239c0b70505df79d852c7e6a27c6dadb/README.md#build), then run this in the **MSYS2 CLANG64** shell:

```bash
bash engine/build.sh
```

## Credits and licence

ChronoRixun maintains this edition. The engine is based on [victorgbd/mlb_pc](https://github.com/victorgbd/mlb_pc) and [shadPS4](https://github.com/shadps4-emu/shadPS4). See the [pinned engine's credits](https://github.com/ChronoRixun/show24-pc/blob/7e9ba2d0239c0b70505df79d852c7e6a27c6dadb/README.md#credits) and [LEGAL.md](LEGAL.md).

The edition's scripts, data and art are under the [MIT licence](LICENSE). The engine patches are under [GPL-2.0-or-later](LICENSE-GPL-2.0), the licence of the pinned engine.
