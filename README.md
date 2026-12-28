# Coaster Manager

**Save, rebuild and share rollercoasters in Two Point Museum.**

[Download v1.1.11](https://github.com/SeanB-Mod/Coaster-Manager/releases/tag/v1.1.11) · [Release notes](RELEASE_NOTES.md)

Windows x64 · Two Point Museum 13.0.253786 · Requires the Funfair DLC and [TPM Mod Loader](https://github.com/SeanB-Mod/TPM-Mod-Loader).

The Windows DLL in Mods/ is v1.1.11. The source/ directory contains the v1.1.5 baseline. The [release build script](build-tools/coaster-queue-fix/build_release.py) reproduces v1.1.11 from the November AutoFinish DLL and the matching game assembly. See the [release history](CHANGELOG.md) and [build instructions](docs/releases/v1.1.11/README.md).

## Performance observed with v1.1.5

| Condition | Observed FPS |
|---|---:|
| Earlier Coaster Manager on its own | 42 |
| v1.1.5 on its own | 48–52 |
| Earlier full mod setup | 39–40 |
| v1.1.5 with other mods (user report) | 43–50 |

FPS depends on the scene, hardware and other loaded mods; measurements are not a reproducible frame-time benchmark. The latest supplied loader log was still in selective-loading mode (Coaster Manager only), so the stated full-mod result has not yet been independently validated from a loader log.

## Features and behaviour

- Save rollercoaster layouts with name and screenshot; browse, preview and reuse `.coaster` templates.
- Preview/place a station and reconstruct supports and track through the guarded native construction process.
- Placed-coaster Thrill, Nausea and Ferocity are refreshed using the native spline calculation.
- Template browser displays station + track + £500 per support + £500 per decoration. Steam blueprint Create/Update descriptions use the same full total without changing existing `.coaster` metadata.
- Ordered Save Template UI discovery uses a two-second retry after unsuccessful searches; this avoids the v1.1.3 unsorted-search regression that caused nonfunctional buttons.
- Shared Unity icon/tooltip prefab assets are cached across browser refreshes where valid, reducing redundant global searches.

## Compatibility and caveats

- Two Point Museum for Windows x64, with rollercoaster/Funfair DLC and a working native DLL mod loader.
- The release includes compatibility checks for the December public Windows build. Changed game code may cause features to fail closed until revalidated; don't bypass checks.
- This is a **native DLL mod**, not a standalone BepInEx managed plugin.
- Some template placements were safely rejected by orientation-validation guards in the development logs. No guard was weakened for this release.
- One-off opening/rendering work can still cause short hitches; the refresh cache is not a complete removal of first-time UI costs.
- Debug/performance logs remain enabled, with an 8 MiB logging budget and rotation. The release identifies itself as v1.1.11 in the log. They may be reduced in a separately tested future version.
- No Mac/Steam Deck native builds included in this release.

## Installation (Windows)

1. Exit Two Point Museum and back up any older `TPM-Coaster-Tools.dll` **outside** the game's mod folders.
2. Copy `Mods/TPM-Coaster-Tools.dll` into the game directory's `Mods` folder.
3. For manual installs with TPM Mod Loader v1.3, add an unused numbered entry for `TPM-Coaster-Tools.dll` under `[Mods]` in `Mods/loader.ini`; local DLLs aren't auto-discovered.
4. Restart the game. Confirm the DLL loads in `Mods/Logs/loader.log`.

Steam Workshop subscribers should update via the existing Workshop item instead of installing an additional manual copy. Read [INSTALL-WINDOWS.txt](INSTALL-WINDOWS.txt) for diagnostic loader settings and full steps. **Do not delete saved coaster templates.**

## Building from source

Use [source/build.cmd](source/build.cmd) with clang-cl and lld-link to build the v1.1.5 source baseline. Follow the [v1.1.11 build instructions](docs/releases/v1.1.11/README.md) to apply the December patches and verify the result against [SHA256SUMS.txt](SHA256SUMS.txt). The combined build passed Build and Save Template in game before the five log strings were updated for release. [Earlier validation](RELEASE_VALIDATION.json) covers v1.1.5.

## Project status and licensing

Windows x64 v1.1.11 is the current release. Native game updates may require compatibility review. No open-source licence was supplied with this package; a public repository alone does not grant reuse or redistribution permissions.
