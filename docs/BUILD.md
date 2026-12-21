# Build Dungeon Craft Revival for Windows

The supported target is x86 Windows. Use a 64-bit Windows build host with PowerShell, `tar.exe` and `curl.exe`. The build script verifies the pinned downloads for LLVM-MinGW 20261202 (Clang 23.1.7, UCRT), CMake 3.31.8, Ninja 1.13.1 and SDL 3.4.22. The editor uses libpng 1.6.37 and zlib 1.1.4. The SDL development package supplies headers and the import library. The production DLL is compiled from SDL source.

## Build Dungeon Craft Revival v1.0.2

Use the [v1.0.2 corresponding source](https://github.com/bonebrah/DungeonCraft-Revival/releases/download/v1.0.2/DungeonCraftRevival-1.0.2-Corresponding-Source.zip) to reproduce the complete release. For previous builds use the [v1.0.1 guide](https://github.com/bonebrah/DungeonCraft-Revival/blob/v1.0.1/docs/BUILD.md) or the [original v1.0.0 instructions](#reproduce-the-original-v100-release).

In PowerShell, run the following from the root of this checkout.

```powershell
.\scripts\build-foss.ps1
Get-FileHash .\bld\foss\bin\DungeonCraftRevivalEditor.exe, .\bld\foss\bin\DungeonCraftRevival.exe, .\bld\foss\bin\SDL3.dll -Algorithm SHA256
```

The default output folder is `bld/foss/bin`. The Dungeon Craft Revival Editor and Dungeon Craft Revival Player need configuration, artwork and game data. Assemble the portable kit to run them. The editor verifies the companion player and SDL runtime before export. If you deliberately change a companion binary, review the pins in `src/UAFWinEd/GameExport.cpp` and rebuild the editor with the intended hashes.

## Reproduce the v1.0.2 packages offline

Extract the entire corresponding-source ZIP to a short path. Use PowerShell 7 from its root. Prepare the SDK and tools once on a connected PC, then transfer the Tools folder and the extracted source to the build PC. The compiler and build tools are external prerequisites. Use Python 3.11 or newer for assembly.

```powershell
.\Source\scripts\build-foss.ps1 -PrepareOnly -ToolsRoot "$PWD\Tools"
.\Source\scripts\build-foss.ps1 -Offline -LinkTrace -ToolsRoot "$PWD\Tools" -DependencyCache "$PWD\Dependency-Source" -BuildRoot "$PWD\Build" *> Build.log
if ($LASTEXITCODE) { throw 'Build failed. See Build.log' }
Get-FileHash .\Build\bin\*.exe, .\Build\bin\SDL3.dll
python -B Source/scripts/release/reassemble.py Build/bin Packages
```

The recipe checks the compiled files and every supporting input against the released hashes. It writes `DungeonCraftRevival-1.0.2-Portable.zip` and `DungeonCraftRevival-1.0.2-Player.zip`. Use File Explorer to extract a complete package and run its root command files. See `Documentation/SHA256SUMS.txt` inside either package.

## Maintainer assembly from Git

Use a clean v1.0.2 checkout with Git, Python 3.11 or newer and PowerShell 7. The offline recipe above is sufficient to reproduce the two runtime kits from corresponding source. The following procedure creates the full release set, including a fresh editor export and a comparison of the linked runtime against the reviewed source inventory.

In these examples, `C:\DCR` is a short working directory of your choice. Put the [v1.0.1 Portable and Corresponding-Source ZIPs](https://github.com/bonebrah/DungeonCraft-Revival/releases/tag/v1.0.1) in `Inputs`. The scripts check the SHA-256 of both archives. They supply the independent starter, editor resources, notices and dependency sources. Galactic Expedition comes from [the editable design in this checkout](../demos/GalacticExpedition/Adventure.dsn). All executables and copies of SDL3.dll come from the new build.

1. Start with new `Build`, `Preview` and `Stage` directories. From the checkout root on a connected machine, build with linker traces and assemble a preview of the portable kit.

```powershell
.\scripts\build-foss.ps1 -LinkTrace -ToolsRoot C:\DCR\Tools -BuildRoot C:\DCR\Build *> C:\DCR\Build.log
if ($LASTEXITCODE) { throw 'Build failed. See C:\DCR\Build.log' }
python -B scripts/release/assemble_dcr.py --inputs C:\DCR\Inputs --build C:\DCR\Build --output C:\DCR\Preview
```

2. Run `C:\DCR\Preview\DungeonCraftRevival-1.0.2-Portable\Open Editor.cmd`. Use **File → Export Game…**, review validation and choose `C:\DCR\Export` as the destination parent. Name the folder `Galactic Expedition`. Keep `DungeonCraftRevival.exe` as the executable and leave the character roster unselected. Close the editor. Keep this export untouched until assembly so its files match `ExportManifest.json`.
3. From the same clean checkout, assemble both kits, archive their sources, verify the packages and write the checksums. The example uses CycloneDX CLI at `C:\DCR\cyclonedx.exe` for schema validation. Omitting `--validator` skips that check.

```powershell
python -B scripts/release/assemble_dcr.py --inputs C:\DCR\Inputs --build C:\DCR\Build --export "C:\DCR\Export\Galactic Expedition" --output C:\DCR\Stage --no-extract
python -B scripts/release/package_sources.py --original C:\DCR\Inputs\DungeonCraftRevival-1.0.1-Corresponding-Source.zip --packages C:\DCR\Stage
python -B scripts/release/release_evidence.py --packages C:\DCR\Stage --commit (git rev-parse HEAD) --build C:\DCR\Build --link-log C:\DCR\Build.log --validator C:\DCR\cyclonedx.exe
python -B scripts/release/release_manifest.py C:\DCR\Stage
```

The last command replaces the preliminary two-kit checksum list with one covering all eight companion files. ZIP timestamps are fixed packaging metadata. Compression may vary with zlib. The file manifests identify the uncompressed bytes.

### Identifying a v1.0.2 build

The release number is **1.0.2**. Windows file and product properties use **1.0.2.0**. The shared `PRODUCT_VER` and `ENGINE_VER` constants in [Globals.cpp](../src/Shared/Globals.cpp) remain **5.29** for data compatibility. Keep the public version in `src/Shared/DcrVersion.h` separate from those constants.

The source stamps start with the 40-character v1.0.1 base commit, followed by `+local.` and a SHA-256 digest. To reproduce a stamp, compare with the v1.0.1 source and include both **added and modified** files, including `docs/foss/NOTICE-DENZI.txt` for the editor.

| Stamp | Files to include |
| --- | --- |
| Player | Changes under `src/Shared`, `src/UAFWin` and `src/foss`, excluding `src/foss/editor`. |
| Editor | Changes under `src` and `docs/foss`, including the companion player pin in `GameExport.cpp`. |

Sort the repository-relative paths case-sensitively, using forward slashes. For each file, write its lowercase SHA-256, two spaces, its path and LF as a UTF-8 line. Hash the resulting list. These stamps stay fixed across builds until a maintainer updates them. Review the stamps and export pins before distributing a changed build.

| v1.0.2 reference build | SHA-256 |
| --- | --- |
| `DungeonCraftRevival.exe` | `efc598d248dba175897e17ac4479c2fb64fe13a4374845e1ecd2d84249e09912` |
| `DungeonCraftRevivalEditor.exe` | `c2ee1cc2223839e30eb7e69e3b0fb90d97a5020d7f5a64df08e573fd9844d57d` |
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
