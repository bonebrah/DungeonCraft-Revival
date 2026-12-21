# SPDX-FileCopyrightText: 2026 Dungeon Craft Revival contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Seal the verified release set and bind it to the reviewed Git commit."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from assemble_dcr import PREFIX, ROOT, VERSION, pretty, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packages", type=Path)
    folder = parser.parse_args().packages
    with ZipFile(folder / (PREFIX + "Licensing-Evidence.zip")) as archive:
        review = json.loads(archive.read("review.json"))
    files = {p.name: sha(p.read_bytes()) for p in folder.glob(PREFIX + "*.zip")}
    if len(files) != 6 or len(review["archives"]) != 4 or not review["archives"].items() <= files.items():
        raise ValueError("Archive set does not match the review")
    notes = PREFIX + "RELEASE-NOTES.md"
    manifest = PREFIX + "release-artifacts.json"
    source = (ROOT / "docs/RELEASE-NOTES.md").read_bytes()
    with ZipFile(folder / (PREFIX + "Public-Source.zip")) as archive:
        if source != archive.read("docs/RELEASE-NOTES.md"):
            raise ValueError("Release notes differ from public source")
    files[notes] = sha(source)
    data = pretty({
        "product": "Dungeon Craft Revival", "releaseTag": "v" + VERSION,
        "packagingRevision": VERSION, "publicCommit": review["commit"],
        "archives": review["archives"], "binaries": review["binaries"],
        "additionalAssets": {n: files[n] for n in sorted(files) if n not in review["archives"]},
    })
    for name, content in ((notes, source), (manifest, data)):
        with (folder / name).open("xb") as file:
            file.write(content)
    files[manifest] = sha(data)
    (folder / (PREFIX + "SHA256SUMS.txt")).write_bytes(
        "".join(f"{files[n]}  {n}\n" for n in sorted(files)).encode())


if __name__ == "__main__":
    main()
