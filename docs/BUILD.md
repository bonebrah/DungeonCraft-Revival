# Build Dungeon Craft Revival for Windows

The supported target is x86 Windows. Use a 64-bit Windows build host with PowerShell, `tar.exe` and `curl.exe`. The build script verifies the pinned downloads for LLVM-MinGW 20261202 (Clang 23.1.7, UCRT), CMake 3.31.8, Ninja 1.13.1 and SDL 3.4.22. The editor uses libpng 1.6.37 and zlib 1.1.4. The SDL development package supplies headers and the import library. The production DLL is compiled from SDL source.

## Build Dungeon Craft Revival v1.0.1

This is a source-only update. Use the v1.0.1 source tree for the Revival editor and player. To reproduce the published v1.0.0 binaries, use the [original build instructions](#reproduce-the-original-v100-release) below.

In PowerShell, run the following from the root of this checkout.

```powershell
.\scripts\build-foss.ps1
Get-FileHash .\bld\foss\bin\DungeonCraftRevivalEditor.exe, .\bld\foss\bin\DungeonCraftRevival.exe, .\bld\foss\bin\SDL3.dll -Algorithm SHA256
```

The default output folder is `bld/foss/bin`. The Dungeon Craft Revival Editor and Dungeon Craft Revival Player need configuration, artwork and game data. Assemble the portable kit to run them. The editor verifies the companion player and SDL runtime before export. If you deliberately change a companion binary, review the pins in `src/UAFWinEd/GameExport.cpp` and rebuild the editor with the intended hashes.

## Assemble the DCR packages

Use Python 3.11 or newer. Download the two original runtime archives from [v1.0.0](https://github.com/bonebrah/DungeonCraft-Revival/releases/tag/v1.0.0). Place `DungeonCraft-FOSS-RC3-Portable.zip` and `DungeonCraft-FOSS-RC3-Player.zip` together in a folder such as `C:\DCR\Inputs`. Keep them zipped. From the DCR repository root, use the path to that folder.

```powershell
python -B scripts/release/assemble_dcr.py --inputs C:\DCR\Inputs
```

The original archives supply supporting files for the new builds. The assembler uses the newly built editor, player and SDL3 runtime for the programs in the kits. Use a fresh extraction for testing so an earlier installation or personal saves stay intact.

| Output | Use |
| --- | --- |
| `bld/DungeonCraftRevival-Portable` | Open `Open Editor.cmd` to edit *The Hollow Crypt*. |
| `bld/DungeonCraftRevival-Portable.zip` | Portable editor, starter template, editable demonstration and two playable editions. |
| `bld/DungeonCraftRevival-Player.zip` | Standalone Classic and Expanded editions. |

Inside the kit, the editor is `Editor/DungeonCraftRevivalEditor.exe`. Both `Editor/TemplateDesign.dsn` and `Designs/The Hollow Crypt.dsn` use `DungeonCraftRevival.exe`. The two standalone editions use the game-specific name `HollowCrypt.exe`. Keep each program with its own `SDL3.dll` and supporting files.

The assembler checks the two published input digests and the editor's embedded player and runtime pins. It refuses to replace an existing kit. For another assembly choose a fresh directory with `--output`. Verify both ZIPs against `bld/DungeonCraftRevival-SHA256SUMS.txt`. Each ZIP also carries file checksums in `Documentation/SHA256SUMS.txt`.

### Identifying a v1.0.1 build

The release number is **1.0.1**. Windows file and product properties use **1.0.1.0**. The shared `PRODUCT_VER` and `ENGINE_VER` constants in [Globals.cpp](../src/Shared/Globals.cpp) remain **5.29** for data compatibility. Keep the public version in `src/Shared/DcrVersion.h` separate from those constants.

The source stamps start with the 40-character v1.0.0 base commit, followed by `+local.` and a SHA-256 digest. To reproduce a stamp, compare with the v1.0.0 source and include both **added and modified** files, including `src/Shared/DcrVersion.h`.

| Stamp | Files to include |
| --- | --- |
| Player | Changes under `src/Shared`, `src/UAFWin` and `src/foss`, excluding `src/foss/editor`. |
| Editor | Changes under `src` and `docs/foss`, including the companion player pin in `GameExport.cpp`. |

Sort the repository-relative paths case-sensitively, using forward slashes. For each file, write its lowercase SHA-256, two spaces, its path and LF as a UTF-8 line. Hash the resulting list. These stamps stay fixed across builds until a maintainer updates them. Review the stamps and export pins before distributing a changed build.

| v1.0.1 reference build | SHA-256 |
| --- | --- |
| `DungeonCraftRevival.exe` | `2e5d257e4eab5c692f760801ba3a8d6f8b3013576298d4fc04001985945cf3af` |
| `DungeonCraftRevivalEditor.exe` | `79a428270aa730b4ebce30b2b1b1c8069cee7ef9809b5803ede996c4d08e3368` |
| `SDL3.dll` | `60ca56ab31709c5f764ca5fe722be09300f1c3f592679826566144b479e581de` |

### Compatibility names

Keep the CMake targets `DungeonCraftOpen` and `DungeonCraftEditorOpen` for existing build commands. CMake sets the new executable names separately. Test Saved Design prefers the Revival executable, with a fallback to the old player inside that particular design. New designs and export use the new player. Leave the existing registry keys, window classes, recovery markers, application events and log filenames in place so earlier preferences, integrations and interrupted saves remain recognizable. Extract each kit into a separate writable folder. Existing shortcuts to older installations still start those versions.

## Reproduce the original v1.0.0 release

The following instructions and hashes describe the older [tagged source](https://github.com/bonebrah/DungeonCraft-Revival/tree/v1.0.0). Its archives, programs and recipes keep their original names. DCR builds have separate names and checksums.

Run `.\scripts\build-foss.ps1` from the tagged checkout, the published public source ZIP or the `Source` directory of **DungeonCraft-FOSS-RC3-Corresponding-Source.zip**. The original outputs are `DungeonCraftEditorOpen.exe`, `DungeonCraftOpen.exe` and `SDL3.dll` in `bld/foss/bin`.

### Offline build and assembly for v1.0.0

Extract the corresponding-source archive. Its `Dependency-Source` directory supplies SDK inputs, source for the linked target runtime, build recipes and the vendor notices. On a connected host, prepare the pinned tools. Transfer the complete tool directory to an offline Windows machine and keep the extracted archive layout intact. In these examples `C:\DC\Tools` and `C:\DC\Build` are locations you choose.

```powershell
# Run in Source on the connected host.
.\scripts\build-foss.ps1 -PrepareOnly -ToolsRoot C:\DC\Tools

# Run in Source on the offline host.
.\scripts\build-foss.ps1 -Offline -ToolsRoot C:\DC\Tools -DependencyCache ..\Dependency-Source -BuildRoot C:\DC\Build
Get-FileHash C:\DC\Build\bin\*.exe,C:\DC\Build\bin\SDL3.dll -Algorithm SHA256

# Run in the root of the extracted corresponding-source archive with Python 3.11+.
python -B Packaging\reassemble_portable.py C:\DC\Build\bin C:\DC\Packages
```

| Built file | RC3 SHA-256 |
| --- | --- |
| DungeonCraftEditorOpen.exe | `fa9ab6a37aaeddde7941ceaa9469844a17c91a578bd076a8d3e7c3ee8c276d53` |
| DungeonCraftOpen.exe | `63b66ec52634b6109b2f4b76301cbb73ffcb14956eed61c584a2bb7b78282355` |
| SDL3.dll | `60ca56ab31709c5f764ca5fe722be09300f1c3f592679826566144b479e581de` |

The release embeds the build identifiers `6bcc9bf3951165f850c54604747ff2d65b91fb11` (editor) and `88de04775ff7b1a3cd67fb97c960c22fa1ca13b8` (player). They identify the accepted build inputs and are usable without private Git objects. The editor verifies the companion player and runtime before standalone export. Distributors who deliberately ship a changed companion must update the corresponding pins in `src/UAFWinEd/GameExport.cpp` and rebuild the editor. Tag `v1.0.0` identifies the source used for this distribution. The corrected launchers ship with these same accepted engine, editor and SDL3 hashes.

### Verification for v1.0.0

Add `-LinkTrace` to the build command when reviewing the linked runtime dependencies. The source snapshot includes a crash probe. The following runs it in a disposable process using the example build locations.

```powershell
& C:\DC\Tools\ninja\ninja.exe -C C:\DC\Build dc-crash-probe
& C:\DC\Tools\cmake\cmake-3.31.8-windows-x86_64\bin\cmake.exe -DPROBE=C:/DC/Build/bin/dc-crash-probe.exe -P tests/foss/crash_probe.cmake
```

For package checks use the exact ZIPs, release receipt and checksum file distributed alongside this tag. [Licensing and package verification](LICENSING-AUDIT.md)
