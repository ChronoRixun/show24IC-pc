# International Classic PC disclaimer

This is an unofficial, non-commercial fan project. Sony Interactive Entertainment, San Diego Studio, Major League Baseball and the MLB Players Association are independent of this project and do not endorse or sponsor it. The same goes for every national federation, tournament organiser, club and player. The team names are countries, the shields are original artwork based on national flags, and the player names and facts come from public sources. MLB The Show and related names and marks belong to their owners and identify the games this software works with. The tournament in the edition, its logos and its cup are our own designs and don't represent any real competition.

You need your own legally obtained copy of each game you use. We distribute project code and original documentation. Game dumps, executables, extracted assets, card art and keys are excluded from new contributions and from project packages. This repository includes no game content, copyrighted game art, or Sony, MLB or MLBPA logos. See [CONTRIBUTING.md](CONTRIBUTING.md#what-belongs-in-git) for the content rules. The one thing taken from game data is a list of skin tone values for 15 players, two numbers each, in [tones-r1.json](tools/profile/edition/tones-r1.json), with the source of each.

The port's scripts and documents are under the [MIT licence](LICENSE). The engine patches are under [GPL-2.0-or-later](LICENSE-GPL-2.0), the licence of the engine pinned in [engine/BASE](engine/BASE). The build script fetches the engine with its licence and the third-party notices. Consult the relevant licence for warranty terms.

## Engine and third-party notices

`engine/BASE` pins the source for the native runtime. The engine and its shadPS4-derived renderer are GPL-2.0-or-later. The patches carry the same licence as the engine. The build applies them to the pinned source with its existing copyright and licence notices intact.

| Component | Source and notices in the pinned engine |
| --- | --- |
| Native runtime and shadPS4 | `LICENSE` and `gpu/shadps4/LICENSE`. The engine [credits](https://github.com/ChronoRixun/show24-pc/blob/7e9ba2d0239c0b70505df79d852c7e6a27c6dadb/README.md#credits) identify the bloodborne_pc and shadPS4 lineage. |
| FSR-Vulkan and AMD FidelityFX, Dear ImGui, magic_enum, miniz, Xbyak, LibAtrac9 and Vulkan-Headers | Pinned submodules listed in `.gitmodules`, with notices in their source. FSR-Vulkan's `NOTICE.md` describes its FidelityFX SDK subsets. |
| half, cpp-httplib, sirit and SPIRV-Headers, wepoll, AMD GCN headers, DejaVu fonts and stb | Vendored notices under `gpu/third_party/` and `third_party/stb/`. |
| DLSS bridge, Kenney input prompts and nlohmann/json | `gpu/dlss_bridge/LICENSE.txt` and `packaging/windows/licenses/`. |
| Build dependencies | SDL, Zydis, Vulkan loader and Vulkan Memory Allocator, SPIRV-Tools, SPIRV-Cross, glslang, fmt, Boost, robin-map, xxHash, FFmpeg, protobuf, OpenSSL, zlib and miniupnpc use their own licences. See the pinned engine README for the build package list. |
| Base repo's PKG utility | The upstream `tools/pkg-tool/NOTICE.txt` identifies ps4-pkg-tools and its dependency notices. International Classic uses folder setup. |

LibOrbisPkg is licensed under the GNU Lesser General Public License version 3. This repository and its engine patch series do not include LibOrbisPkg or depend on it. The package unpacker belongs to the separate launcher.

If you represent a rights holder and have a concern, use the [rights holder issue form](https://github.com/ChronoRixun/show24IC-pc/issues/new?template=rights_holder.yml) via **Issues > New issue**. Identify the material by path or release version and ask the maintainer to arrange a private follow-up if needed. Keep private contact details and copies of the disputed material out of the public issue.
