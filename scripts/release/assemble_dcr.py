# SPDX-FileCopyrightText: 2026 Dungeon Craft Revival contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Assemble Dungeon Craft Revival kits from trusted v1.0.0 resources and current builds."""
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
INPUTS = {
    "Portable": "60e251b68c1ea698794acc101d9cfa486fd835895cdcbc602c577eea8f1a855f",
    "Player": "e071056ecc2590cf2a866a52c7fe3f5628142bda5c7e60e989419bfd8255cf46",
}
CHECKS = "Documentation/SHA256SUMS.txt"
PREFIX = f"DungeonCraftRevival-{VERSION}-"
BUILD_INFO = f"""Building Dungeon Craft Revival v{VERSION}

Get {PREFIX}Corresponding-Source.zip from
https://github.com/bonebrah/DungeonCraft-Revival/releases/tag/v{VERSION}
Extract it in full. See Source/docs/BUILD.md and Packaging/README.md for
the offline build, exact runtime inputs, notices and packaging procedure.
Each game's ExportManifest.json records its player and files. The SHA-256
list covers all package files except the list itself.
""".encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pretty(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def checksums(files):
    return "".join(f"{sha(files[n])}  {n}\n" for n in sorted(files) if n != CHECKS).encode()


def update_demo(files, prefix):
    ledger = prefix + "NOTICE-Art-Manifest.txt"
    for name in ("Title.png", "Credits.png"):
        path = prefix + "Resources/" + name
        old = sha(files[path]).encode()
        if files[ledger].count(old) != 1:
            raise ValueError("Missing original artwork credit for " + path)
        files[path] = (ROOT / "demos/HollowCrypt/branding" / name).read_bytes()
        files[ledger] = files[ledger].replace(old, sha(files[path]).encode())
    files[ledger] = files[ledger].replace(b"The launch kit also includes",
                                          b"The corresponding source includes")
    files[ledger] += (b"\r\nDungeon Craft Revival contributors changed only the project lettering on\r\n"
                      b"Title.png and Credits.png in 2026. Both remain CC BY-SA 3.0.\r\n")
    guide = prefix + "ReadMe.txt"
    files[guide] = files[guide].replace(b"local Dungeon Craft demo", b"local Dungeon Craft Revival demo")
    files[guide] = files[guide].replace(
        b"Open Play The Hollow Crypt.cmd. In a copied standalone Game folder, open",
        b"Use the kit's Classic or Expanded launcher. In a standalone game folder, open")


def update_manifest(files, prefix, stamp):
    path = prefix + "ExportManifest.json"
    m = json.loads(files[path])
    m.update(productName="Dungeon Craft Revival", productVersion=VERSION,
             engineSourceRevision=stamp[:40], engineBuildStamp=stamp)
    m["components"][0]["name"] = "Dungeon Craft Revival Player"
    for entry in m["files"]:
        payload = files[prefix + entry["path"]]
        entry.update(size=len(payload), sha256=sha(payload))
        if entry["category"] == "player":
            entry["source"] = "Dungeon Craft Revival Editor companion"
    files[path] = pretty(m)


def assemble(kit, archive):
    if sha(archive.read_bytes()) != INPUTS[kit]:
        raise ValueError(f"Expected the original v1.0.0 {archive.name}")
    with ZipFile(archive) as src:
        files = {n: src.read(n) for n in src.namelist() if not n.endswith("/")}
    portable = kit == "Portable"
    player = (BUILD / "bin" / PLAYER).read_bytes()
    runtime = (BUILD / "bin/SDL3.dll").read_bytes()
    stamp = (BUILD / "dc-engine-source.txt").read_text().strip()
    pins = (ROOT / "src/UAFWinEd/GameExport.cpp").read_text(encoding="utf-8")
    if stamp.encode() not in player or not all(value in pins for value in (sha(player), sha(runtime), stamp)):
        raise ValueError("Companion does not match editor export pins. See docs/BUILD.md.")
    for n in list(files):
        if n.endswith("SDL3.dll"):
            files[n] = runtime
        elif n.endswith("/HollowCrypt.exe"):
            files[n] = player  # Authored game name stays intact.
        elif n.endswith("/DungeonCraft.exe"):
            del files[n]
            files[n.removesuffix("DungeonCraft.exe") + PLAYER] = player
        elif n.endswith("/WINDOWS-RUNTIME-SUPPLEMENT.txt"):
            files[n] = (ROOT / "docs/foss/upstream-notices/LICENSE.windows-runtime-supplement.txt").read_bytes()
        elif n.endswith("/THIRD_PARTY_NOTICES.md"):
            files[n] = (ROOT / "docs/foss/OPEN_PLAYER_NOTICES.md").read_bytes()
        elif n.endswith(".cmd") or n == "README.txt":
            files[n] = (files[n].replace(b"DungeonCraftEditor.exe", EDITOR.encode())
                        .replace(b"Dungeon Craft FOSS RC3", IDENTIFICATION))
    files["Documentation/BUILD.txt"] = BUILD_INFO
    if portable:
        del files["Editor/DungeonCraftEditor.exe"]
        editor = (BUILD / "bin" / EDITOR).read_bytes()
        editor_stamp = (BUILD / "dc-editor-source.txt").read_text().strip()
        if not all(value.encode() in editor for value in (editor_stamp, sha(player), sha(runtime))):
            raise ValueError("Rebuild the editor with this player and runtime before assembling.")
        files["Editor/" + EDITOR] = editor
        files["Notices/EDITOR_NOTICES.md"] = (ROOT / "docs/foss/EDITOR_NOTICES.md").read_bytes()
        files["Documentation/Editor Build.json"] = pretty({
            "product": "Dungeon Craft Revival Editor",
            "productName": "Dungeon Craft Revival",
            "productVersion": VERSION,
            "fileVersion": VERSION + ".0",
            "sourceBuildStamp": editor_stamp,
            "playerBuildStamp": stamp,
            "artifacts": [{"file": n, "sha256": sha(data)} for n, data in
                          [(EDITOR, editor), (PLAYER, player), ("SDL3.dll", runtime)]],
        })
        receipt = "Editor/TemplateDesign.dsn/NOTICE-Assets.txt"
        config = files["Editor/TemplateDesign.dsn/Data/config.txt"]
        files[receipt] = re.sub(rb"(?m)^[0-9a-f]{64}(?= [|] Data/config[.]txt [|])",
                                sha(config).encode(), files[receipt])
        starter = "Editor/TemplateDesign.dsn/ReadMe.txt"
        files[starter] = files[starter].replace(b"Dungeon Craft starter", b"Dungeon Craft Revival starter")
        update_demo(files, "Designs/The Hollow Crypt.dsn/")
    for prefix in ("Games/Classic/", "Games/Expanded/"):
        update_demo(files, prefix)
        update_manifest(files, prefix, stamp)
    files[CHECKS] = checksums(files)
    return files


def write_archive(archive, files, starter=False):
    """Keep ZIP headers independent of local filesystem dates and attributes."""
    with ZipFile(archive, "x", ZIP_DEFLATED) as z:
        def entry(name):
            header = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            header.create_system = 0
            return header

        if starter:
            folder = entry("Editor/TemplateDesign.dsn/Saves/")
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
    p.add_argument("--no-extract", action="store_true")
    args = p.parse_args()
    BUILD = args.build
    dest = args.output
    folder = dest / (PREFIX + "Portable")
    zips = {kit: dest / f"{PREFIX}{kit}.zip" for kit in INPUTS}
    receipt = dest / (PREFIX + "SHA256SUMS.txt")
    if any(f.exists() or f.is_symlink() for f in (folder, receipt, *zips.values())):
        p.error("Choose a fresh --output folder to protect existing installations and saves.")
    dest.mkdir(exist_ok=True, parents=True)
    sums = {}
    for kit, archive in zips.items():
        files = assemble(kit, args.inputs / f"DungeonCraft-FOSS-RC3-{kit}.zip")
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
