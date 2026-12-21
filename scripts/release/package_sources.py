# SPDX-FileCopyrightText: 2026 Dungeon Craft Revival contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Package a clean DCR Git tree, verified editable inputs and two runtime recipes."""
import argparse
import json
import subprocess
from pathlib import Path
from zipfile import ZipFile

from assemble_dcr import ROOT, PREFIX, EDITOR, PLAYER, VERSION, pretty, sha, write_archive

ORIGINAL = "ff22f767de264959d95cc6ccf4b683063664eed6f149b5575dffbfadd22eab36"


def source_zip(path, files):
    files["ARCHIVE-SHA256SUMS.txt"] = "".join(
        f"{sha(files[n])}  {n}\n" for n in sorted(files)).encode()
    write_archive(path, files)


def refresh_games(files, kit):
    # Keep the original authors' inputs and credit ledgers with each adaptation.
    game = "Game-Source/"
    demo = game + "demos/HollowCrypt/"
    files[game + "README.txt"] = files[game + "README.txt"].replace(
        b"FOSS RC3", f"Dungeon Craft Revival v{VERSION}".encode())
    files[game + "README.txt"] += (
        b"\nHistorical authoring scripts and their notes retain original program names.\n"
        b"Use Source/demos/HollowCrypt/branding for the revised cards and Packaging/README.md\n"
        b"to reproduce the current DCR runtime kits.\n")
    for dst, src in [(game + "templates/OriginalGame.dsn/", "Editor/TemplateDesign.dsn/"),
                     (demo + "Adventure.dsn/", "Designs/The Hollow Crypt.dsn/"),
                     (game + "Accepted-Editions/Classic/", "Games/Classic/"),
                     (game + "Accepted-Editions/Expanded/", "Games/Expanded/")]:
        for name in list(files):
            if name.startswith(dst) and src + name[len(dst):] in kit:
                files[name] = kit[src + name[len(dst):]]
        if dst + "Source-Files.json" in files:
            files[dst + "Source-Files.json"] = pretty({
                n[len(dst):]: sha(files[n]) for n in sorted(files)
                if n.startswith(dst) and n != dst + "Source-Files.json"})
    for notice in ("NOTICE-Art-Manifest.txt", "ReadMe.txt"):
        files[demo + "Notices/" + notice] = kit["Games/Classic/" + notice]
    index = demo + "Art/AssetManifest.json"
    ledger = json.loads(files[index])
    for image in ("Resources/Title.png", "Resources/Credits.png"):
        ledger[image]["sha256"] = sha(kit["Games/Classic/" + image])
        ledger[image]["adaptation"] += " DCR contributors updated the project lettering in 2026."
    files[index] = pretty(ledger)
    script = demo + "Art/convert.py"
    files[script] = files[script].replace(b'"DUNGEON CRAFT",8', b'"DUNGEON CRAFT REVIVAL",8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", type=Path, required=True, help="v1.0.0 corresponding source")
    parser.add_argument("--packages", type=Path, required=True)
    args = parser.parse_args()
    if sha(args.original.read_bytes()) != ORIGINAL:
        parser.error("Unexpected original corresponding source")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT):
        parser.error("Use a clean checkout")
    paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    tree = {n: (ROOT / n).read_bytes() for n in paths if n}
    packages = args.packages
    source_zip(packages / (PREFIX + "Public-Source.zip"), tree.copy())
    files = {"Source/" + n: v for n, v in tree.items()}
    with ZipFile(args.original) as old:
        files.update({n: old.read(n) for n in old.namelist()
                      if n.startswith(("Game-Source/", "Dependency-Source/", "Notices/"))
                      and not n.endswith("/")})
    recipes = {}
    for kit in ("Portable", "Player"):
        with ZipFile(packages / (PREFIX + kit + ".zip")) as runtime:
            data = {n: runtime.read(n) for n in runtime.namelist() if not n.endswith("/")}
        if kit == "Portable":
            refresh_games(files, data)
        lookup = {sha(v): n for n, v in files.items()}
        recipes[kit] = recipe = {}
        for name, content in sorted(data.items()):
            digest = sha(content)
            base = Path(name).name
            if base.endswith((".exe", ".dll")):
                path = "bin/" + (PLAYER if base == "HollowCrypt.exe" else base)
                if path not in ("bin/" + EDITOR, "bin/" + PLAYER, "bin/SDL3.dll"):
                    raise ValueError(name)
            elif digest in lookup:
                path = lookup[digest]
            else:
                path = "Packaging/Release-Files/" + kit + "/" + name
                lookup[digest] = path
                files[path] = content
            recipe[name] = [path, digest]
    files["Packaging/layouts.json"] = pretty(recipes)
    files["Packaging/README.md"] = f"""# Dungeon Craft Revival v{VERSION}

Read [the build guide](../Source/docs/BUILD.md). Build from Source with the
sibling Dependency-Source directory and the documented toolchain. From this
archive's root, run the following with Python 3.11 or later and a new output path.

    python -B Source/scripts/release/reassemble.py Build/bin Packages

The recipe verifies every input including both EXEs and SDL3.dll. It produces
the Portable and Player ZIPs without a Git checkout or previous runtime kits.
ZIP headers use a fixed packaging date. Compression can differ across zlib
versions. Compare extracted bytes with Documentation/SHA256SUMS.txt.

Game-Source includes historical design authoring scripts and notes for
provenance. Their older tool paths describe the original art and data pipeline.
Use the shipped editable adventure and the DCR editor for current authoring.
All original license terms and the adapted image grants still apply.
""".encode()
    source_zip(packages / (PREFIX + "Corresponding-Source.zip"), files)


if __name__ == "__main__":
    main()
