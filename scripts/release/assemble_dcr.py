# SPDX-FileCopyrightText: 2026 Dungeon Craft Revival contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Assemble Dungeon Craft Revival kits from the original starter, reviewed design and current builds."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "bld/foss"
VERSION = re.search(r'^#define DCR_VERSION "([0-9.]+)"',
                    (ROOT / "src/Shared/DcrVersion.h").read_text(), re.MULTILINE)[1]
IDENTIFICATION = ("Dungeon Craft Revival v" + VERSION).encode("ascii")
EDITOR = "DungeonCraftRevivalEditor.exe"
PLAYER = "DungeonCraftRevival.exe"
CHECKS = "Documentation/SHA256SUMS.txt"
PREFIX = f"DungeonCraftRevival-{VERSION}-"
BUILD_INFO = f"""Building Dungeon Craft Revival v{VERSION}

Get {PREFIX}Corresponding-Source.zip from
https://github.com/bonebrah/DungeonCraft-Revival/releases/tag/v{VERSION}
Extract it in full. See Source/docs/BUILD.md and Packaging/README.md for
the offline build, exact runtime inputs, notices and packaging procedure.
The standalone ExportManifest.json records its player and files. The SHA-256
list covers all package files except the list itself.
""".encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pretty(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def checksums(files):
    return "".join(f"{sha(files[n])}  {n}\n" for n in sorted(files) if n != CHECKS).encode()


DEMO = "Galactic Expedition"
DESIGN = "Designs/" + DEMO + ".dsn/"
GAME = "Games/" + DEMO + "/"
ASSETS = ROOT / "demos/GalacticExpedition/Adventure.dsn"
BASE = "DungeonCraftRevival-1.0.1-Portable.zip"
BASE_SHA = "8ecce25332e8853c1044a32d8b5a3cf3b5dc1f1dac1e22b2d535a7593fe726b5"


def launch(folder, program, design=False):
    destination = folder.rstrip("/").replace("/", "\\")
    design_dir = DESIGN.rstrip("/").replace("/", "\\")
    arg = f' "%kit%{design_dir}"' if design else ""
    data = design_dir if design else destination
    return (f"""@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "kit=%~dp0"
pushd "%kit%{destination}" || goto failed
if not exist ".\\{program}" goto missing
if not exist ".\\SDL3.dll" goto missing
if not exist "%kit%{data}\\Data\\game.dat" goto missing
start "" ".\\{program}"{arg}
if errorlevel 1 goto missing
popd
exit /b 0
:missing
popd
:failed
echo Extract the entire Dungeon Craft Revival ZIP into a writable folder before launching.
pause
exit /b 1
""".replace("\n", "\r\n")).encode("ascii")


def adventure():
    files = {}
    for path in ASSETS.rglob("*"):
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            raise ValueError("Linked adventure file")
        if path.is_dir():
            continue
        n = path.relative_to(ASSETS).as_posix()
        if not (re.fullmatch(r"Data/([\w-]+\.(dat|lvl)|AI_Script\.BLK|config\.txt)", n)
                or re.fullmatch(r"Resources/[^/]+\.(png|mp3|wav)", n, re.I)
                or re.fullmatch(r"(ReadMe|NOTICE[-\w]*|LICENSE[-\w]*|Attribution)\.(txt|md|json)", n)):
            raise ValueError("Unexpected design file " + n)
        files[n] = path.read_bytes()
    return files


def assemble(kit, archive, exported=None):
    if sha(archive.read_bytes()) != BASE_SHA:
        raise ValueError("Expected the original " + BASE)
    portable = kit == "Portable"
    keep = ["Notices/", "Distribution/Third-party notices/"]
    if portable:
        keep += ["Editor/", "Distribution/Tideglass.txt"]
    with ZipFile(archive) as src:
        files = {n: src.read(n) for n in src.namelist()
                 if not n.endswith("/") and n.startswith(tuple(keep))}
    if not portable:
        for n in ("EDITOR_NOTICES.md", "libpng-1.6.37.LICENSE.txt", "zlib-1.1.4-README.txt"):
            files.pop("Notices/" + n)
    files["Notices/NOTICE-DENZI.txt"] = (ROOT / "docs/foss/NOTICE-DENZI.txt").read_bytes()
    files["Notices/THIRD_PARTY_NOTICES.md"] = (ROOT / "docs/foss/OPEN_PLAYER_NOTICES.md").read_bytes()
    files["Documentation/BUILD.txt"] = BUILD_INFO
    player = (BUILD / "bin" / PLAYER).read_bytes()
    runtime = (BUILD / "bin/SDL3.dll").read_bytes()
    stamp = (BUILD / "dc-engine-source.txt").read_text().strip()
    pins = (ROOT / "src/UAFWinEd/GameExport.cpp").read_text(encoding="utf-8")
    if stamp.encode() not in player or not all(value in pins for value in (sha(player), sha(runtime), stamp)):
        raise ValueError("Companion does not match editor export pins. See docs/BUILD.md.")
    game = adventure()
    game.update({PLAYER: player, "SDL3.dll": runtime})
    folder = DESIGN if portable else GAME
    if portable:
        editor = (BUILD / "bin" / EDITOR).read_bytes()
        editor_stamp = (BUILD / "dc-editor-source.txt").read_text().strip()
        if not all(value.encode() in editor for value in (editor_stamp, sha(player), sha(runtime))):
            raise ValueError("Rebuild the editor with this player and runtime before assembling.")
        files["Editor/" + EDITOR] = editor
        files["Editor/SDL3.dll"] = files["Editor/TemplateDesign.dsn/SDL3.dll"] = runtime
        files["Editor/TemplateDesign.dsn/" + PLAYER] = player
        files["Notices/EDITOR_NOTICES.md"] = (ROOT / "docs/foss/EDITOR_NOTICES.md").read_bytes()
        files["Documentation/Editor Build.json"] = pretty({
            "product": "Dungeon Craft Revival Editor", "productName": "Dungeon Craft Revival",
            "productVersion": VERSION, "fileVersion": VERSION + ".0",
            "sourceBuildStamp": editor_stamp, "playerBuildStamp": stamp,
            "artifacts": [{"file": n, "sha256": sha(data)} for n, data in
                          [(EDITOR, editor), (PLAYER, player), ("SDL3.dll", runtime)]],
        })
        files["Open Editor.cmd"] = launch("Editor/", EDITOR, True)
    else:
        manifest = (exported / "ExportManifest.json").read_bytes()
        m = json.loads(manifest)
        if (m["game"], m["productVersion"], m["engineBuildStamp"], m["executable"],
                m["characterRosterSelected"]) != (DEMO, VERSION, stamp, PLAYER, False):
            raise ValueError("Wrong export or private roster selected")
        game.update({n: data for n, data in files.items() if n.startswith("Notices/")})
        expected = {n: sha(data) for n, data in game.items()}
        listed = {row["path"]: row["sha256"].lower() for row in m["files"]}
        actual = {p.relative_to(exported).as_posix(): sha(p.read_bytes())
                  for p in exported.rglob("*") if p.is_file() and p.name != "ExportManifest.json"}
        if actual != expected or listed != expected or len(listed) != len(m["files"]):
            raise ValueError("Export differs from production inputs: " + str(set(actual.items()) ^ set(expected.items())))
        game["ExportManifest.json"] = manifest
    files.update({folder + name: data for name, data in game.items()})
    files["Play Galactic Expedition.cmd"] = launch(folder, PLAYER)
    author = ("Open Editor.cmd opens Galactic Expedition for editing. File > New creates a separate\n"
              "adventure from the independent starter. Back up your game before editing.\n\n") if portable else ""
    files["README.txt"] = (f"Dungeon Craft Revival v{VERSION} | Galactic Expedition\n\n"
        "Extract the whole ZIP into a writable directory. Keep the folders together.\n"
        "Run Play Galactic Expedition.cmd. Press Enter at the title, create your crew,\n"
        "add them to the party and begin the adventure. Alt+Enter toggles fullscreen.\n\n"
        + author + f"Game credits and permissions are in {folder}Attribution.md.\n"
        "See Notices for the application licenses and Documentation for checksums and source.\n").encode()
    files[CHECKS] = checksums(files)
    return files


def write_archive(archive, files, starter=False):
    """Keep ZIP headers independent of local filesystem dates and attributes."""
    with ZipFile(archive, "x", ZIP_DEFLATED) as z:
        def entry(name):
            header = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            header.create_system = 0
            return header

        for directory in (["Editor/TemplateDesign.dsn/Saves/", DESIGN + "Saves/"] if starter else ([GAME + "Saves/"] if GAME + PLAYER in files else [])):
            folder = entry(directory)
            folder.external_attr = 0x10
            z.writestr(folder, b"")
        for name in sorted(files):
            z.writestr(entry(name), files[name], compress_type=ZIP_DEFLATED)
    with ZipFile(archive) as z:
        if any(z.read(n) != data for n, data in files.items()):
            raise ValueError(f"ZIP verification failed for {archive}")


def main():
    global BUILD
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inputs", required=True, type=Path)
    p.add_argument("--output", type=Path, default=ROOT / "bld")
    p.add_argument("--build", type=Path, default=BUILD)
    p.add_argument("--export", type=Path, help="Validated fresh editor export of Galactic Expedition")
    p.add_argument("--no-extract", action="store_true")
    args = p.parse_args()
    BUILD = args.build
    dest = args.output
    folder = dest / (PREFIX + "Portable")
    zips = {kit: dest / f"{PREFIX}{kit}.zip" for kit in ("Portable", "Player") if kit == "Portable" or args.export}
    receipt = dest / (PREFIX + "SHA256SUMS.txt")
    if any(f.exists() or f.is_symlink() for f in (folder, receipt, *zips.values())):
        p.error("Choose a fresh --output folder to protect existing installations and saves.")
    dest.mkdir(exist_ok=True, parents=True)
    sums = {}
    for kit, archive in zips.items():
        files = assemble(kit, args.inputs / BASE, args.export)
        write_archive(archive, files, starter=kit == "Portable")
        if kit == "Portable" and not args.no_extract:
            folder.mkdir()
            with ZipFile(archive) as z:
                z.extractall(folder)
        sums[archive.name] = sha(archive.read_bytes())
        print(archive, len(files), "verified files")
    receipt.write_bytes("".join(f"{sums[n]}  {n}\n" for n in sorted(sums)).encode())
    print(receipt.read_text(), end="")


if __name__ == "__main__":
    main()
