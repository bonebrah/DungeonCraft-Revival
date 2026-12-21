# SPDX-FileCopyrightText: 2026 Dungeon Craft Revival contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Reproduce the runtime kits from the extracted DCR corresponding source."""
import argparse
import json
from pathlib import Path

from assemble_dcr import ROOT, PREFIX, sha, write_archive


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bin", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    base = ROOT.parent
    layouts = json.loads((base / "Packaging/layouts.json").read_bytes())
    args.output.mkdir(parents=True, exist_ok=True)
    for kit, layout in layouts.items():
        files = {}
        for name, (path, digest) in layout.items():
            data = (args.bin / path[4:] if path.startswith("bin/") else base / path).read_bytes()
            if sha(data) != digest:
                raise ValueError(f"Unexpected SHA-256 for {path}")
            files[name] = data
        archive = args.output / (PREFIX + kit + ".zip")
        write_archive(archive, files, starter=kit == "Portable")
        print(sha(archive.read_bytes()), archive.name)


if __name__ == "__main__":
    main()
