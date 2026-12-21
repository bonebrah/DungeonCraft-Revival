# SPDX-FileCopyrightText: 2026 Dungeon Craft Revival contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Verify the DCR ZIPs and produce versioned CycloneDX and licensing archives."""
import argparse
from collections import Counter
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
from zipfile import ZipFile

from assemble_dcr import EDITOR, PLAYER, PREFIX, ROOT, VERSION, write_archive, DESIGN, GAME
from verify_exclusions import walk
from verify_header_grants import inspect
from verify_public_packages import digest, parse_manifest, require


PRODUCT = "Dungeon Craft Revival"
LABELS = ("Portable", "Player", "Public-Source", "Corresponding-Source")
BINS = {"editor": EDITOR, "player": PLAYER, "sdl": "SDL3.dll"}
MANIFEST = "ARCHIVE-SHA256SUMS.txt"
FONTS = (".fon", ".fnt", ".ttf", ".ttc", ".otc", ".otf", ".woff", ".woff2", ".pfb")
UPSTREAM = "docs/foss/upstream-notices/"


def pretty(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def hashes(archive, manifest):
    entries = [m for m in archive.infolist() if not m.is_dir()]
    inventory = {m.filename: digest(archive.read(m)) for m in entries}
    require(len({k.casefold() for k in inventory}) == len(entries), "Duplicate member")
    require({k: h for k, h in inventory.items() if k != manifest}
            == parse_manifest(archive.read(manifest)), f"Checksum mismatch: {archive.filename}")
    return inventory


def check_source(public, corresponding, commit):
    tree = subprocess.check_output(["git", "-C", ROOT, "ls-tree", "-rz", commit])
    records = {}
    for entry in tree.rstrip(b"\0").split(b"\0"):
        meta, name = entry.split(b"\t", 1)
        mode, kind, sha = meta.split()
        require(kind == b"blob" and mode.startswith(b"100"), "Expected regular Git files")
        records[name.decode()] = sha.decode()
    require(set(records) | {MANIFEST} == {m.filename for m in public.infolist() if not m.is_dir()}, "Git file list differs")
    require(set(records) == {k[7:] for k in corresponding if k.startswith("Source/")}, "Source/ differs")
    for name, sha in records.items():
        data = public.read(name)
        blob = b"blob " + str(len(data)).encode() + b"\0" + data
        require(hashlib.sha1(blob).hexdigest() == sha and digest(data) == corresponding["Source/" + name],
                f"Source differs: {name}")
    return len(records)


def check_media(archive, inventory, portable):
    fonts = [k for k in inventory if k.lower().endswith(FONTS)]
    require(not fonts, f"Unreviewed fonts: {fonts}")
    result = {"bundledFontFiles": fonts, "artwork": {}}
    base = DESIGN if portable else GAME
    require(all(n not in inventory for n in ("Play Hollow Crypt Classic.cmd", "Play Hollow Crypt Expanded.cmd")),
            "Unexpected extra demo")
    require(not any(n.lower().endswith((".chr", ".pty", ".log", ".replay", ".bak"))
                    or "jam-palette" in n.lower() or "hollowcrypt" in n.lower() for n in inventory),
            "Private files or superseded media")
    if portable:
        starter = "Editor/TemplateDesign.dsn/"
        text = archive.read(starter + "NOTICE-Assets.txt").decode("utf-8-sig")
        rows = re.findall(r"^([a-f0-9]{64})\s*\|\s*([^|]+?)\s*\|", text, re.M)
        actual = {n[len(starter):]: h for n, h in inventory.items()
                  if n.startswith((starter + "Data/", starter + "Resources/"))}
        require(len(rows) == len(actual) == 51 and actual == {n: h for h, n in rows}, "Tideglass receipt")
        result["starterDataAndResources"] = len(rows)
    actual = {n[len(base):]: h for n, h in inventory.items() if n.startswith(base + "Resources/")}
    ledger = json.loads(archive.read(base + "NOTICE-Assets.txt"))
    sources = ledger["sources"]
    require(len(ledger["files"]) == len(actual) > 0 and
            {row["path"]: row["sha256"] for row in ledger["files"]} == actual, "Adventure asset inventory")
    for row in ledger["files"]:
        require(row["status"] == "documented" and row["license"] not in ("", "NOASSERTION", "NONE")
                and row["sources"] and all(s in sources and sources[s]["license"] not in
                ("", "NOASSERTION", "NONE") for s in row["sources"]), "Unresolved media: " + row["path"])
    require(inventory[base + "Attribution.md"], "Missing credits")
    result["artwork"][base] = Counter(row["license"] for row in ledger["files"])
    if not portable:
        manifest = json.loads(archive.read(base + "ExportManifest.json"))
        actual = {n[len(base):]: h for n, h in inventory.items()
                  if n.startswith(base) and n != base + "ExportManifest.json"}
        require(manifest["productVersion"] == VERSION and manifest["game"] == "Galactic Expedition"
                and not manifest["characterRosterSelected"] and
                {row["path"]: row["sha256"].lower() for row in manifest["files"]} == actual, "Export identity")
    return result


def check_notices(inventory, public, portable):
    shared = {
        "NOTICE-DENZI.txt": "docs/foss/NOTICE-DENZI.txt",
        "LICENSE.txt": "LICENSE", "COPYING.LIB.txt": "docs/audit/COPYING.LIB",
        "THIRD_PARTY_NOTICES.md": "docs/foss/OPEN_PLAYER_NOTICES.md",
        "WINDOWS-RUNTIME-SUPPLEMENT.txt": UPSTREAM + "LICENSE.windows-runtime-supplement.txt",
        "LLVM-MinGW-target-COPYING.MinGW-w64-runtime.txt": UPSTREAM + "COPYING.mingw-w64-runtime.txt",
    }
    for filename in ("SDL-LICENSE.txt", "SDL-stb_image-LICENSE-excerpt.txt", "LLVM-MinGW-target-COPYING.txt",
                     "LLVM-libcxx-LICENSE.TXT", "LLVM-libcxxabi-LICENSE.TXT", "LLVM-libunwind-LICENSE.TXT",
                     "LLVM-compiler-rt-LICENSE.TXT"):
        shared[filename] = UPSTREAM + filename
    expected = {base + "Notices/" + name: source for base in (("",) if portable else ("", GAME))
                for name, source in shared.items()}
    if portable:
        expected.update({"Notices/EDITOR_NOTICES.md": "docs/foss/EDITOR_NOTICES.md",
                         "Notices/libpng-1.6.37.LICENSE.txt": "docs/audit/libpng-1.6.37.LICENSE.txt",
                         "Notices/zlib-1.1.4-README.txt": UPSTREAM + "zlib-1.1.4-README.txt"})
    for name, source in expected.items():
        require(inventory[name] == public[source], f"Different notice: {name}")
    return expected


def check_linkage(build, link_log, closure, binary_hashes):
    for key, name in BINS.items():
        require(digest((build / "bin" / name).read_bytes()) == binary_hashes[key], f"Build mismatch: {name}")
    text = link_log.read_text(encoding="utf-8-sig", errors="replace").replace("\\", "/")
    traces = {"SDL3": (build / "sdl-runtime/trace/build.log").read_text(
        encoding="utf-8-sig", errors="replace").replace("\\", "/")}
    for key in ("player", "editor"):
        marker = "Linking CXX executable bin/" + BINS[key]
        require(text.count(marker) == 1, f"Need a single clean -LinkTrace build: {marker}")
        traces[key] = re.split(r"(?m)^\[\d+/\d+\]", text.split(marker)[1], maxsplit=1)[0]
    report = {}
    for key, trace in traces.items():
        libraries = {Path(s).name for s in re.findall(r"^ld\.lld: Reading (.+?\.a)\s*$", trace, re.M)}
        objects = {("", Path(s).name) for s in re.findall(r"^ld\.lld: Reading ([^\r\n()]+?\.o)\s*$", trace, re.M)}
        objects.update(re.findall(r"^ld\.lld: Loaded (\S+\.a)\(([^()]+)\) for ", trace, re.M))
        reference = closure["targets"][key]
        for field, actual, expected in (("libraries", libraries, set(reference["readLibraries"])),
                                        ("members", objects, {tuple(x) for x in reference["members"]})):
            require(actual == expected, f"{key} {field} differ from dependency sources: {sorted(actual ^ expected)}")
        report[key] = {"librariesRead": len(libraries), "startupAndArchiveMembers": len(objects)}
    return report


def graph(scope, inventories, commit, archives, binary_hashes, rows):
    """Reuse reviewed upstream metadata, bind it to evidence in these four ZIPs."""
    names = {"editor": PRODUCT + " Editor", "player": PRODUCT + " Player", "build": PRODUCT + " build environment"}
    roots = ["player", "media"]
    if scope != "Player":
        roots.append("editor")
    if scope == "Reviewed":
        roots += ["build", "vendor-source"]
    parts = {}
    deps = {}
    for ref, kind, name, version, role, grant, sources, children in rows:
        require(ref not in parts, f"Duplicate component: {ref}")
        if ref in names:
            name, version = names[ref], VERSION
            role = role.replace("Dungeon Craft code", PRODUCT + " code")
        if scope == "Player":
            sources = [s.replace("Portable/" + DESIGN, "Player/" + GAME) for s in sources]
        if ref == "media" and scope == "Player":
            name = "Galactic Expedition adventure and media"
            sources = sources[1:]
            children = [n for n in children if n not in ("starter", "mapart")]
        if ref == "llvm-cxx" and scope != "Reviewed":
            children = []  # Header inputs for recompiling libc++ belong in the source graph.
        if ref == "sdl":
            role = "Source-built Windows x86 DLL. SDL project license and additional per-file notices."
        props = [{"name": "dcr:role", "value": role}]
        for source in sources:
            package, path = source.split("/", 1)
            require(path in inventories[package], "Missing evidence: " + source)
            props.append({"name": "dcr:evidence", "value": source})
        part = {"bom-ref": ref, "type": kind, "name": name, "properties": props}
        if version:
            part["version"] = version
        if grant:
            part["licenses"] = [{"expression": grant}]
        if ref in binary_hashes:
            part["hashes"] = [{"alg": "SHA-256", "content": binary_hashes[ref]}]
            for package in (("Portable", "Player") if scope == "Reviewed" else (scope,)):
                for path, sha in sorted(inventories[package].items()):
                    if sha == binary_hashes[ref]:
                        props.append({"name": "dcr:shippedPath", "value": package + "/" + path})
        parts[ref] = part
        deps[ref] = children
    selected = set()
    pending = roots.copy()
    while pending:
        ref = pending.pop()
        if ref not in selected:
            selected.add(ref)
            pending.extend(deps[ref])
    if scope == "Reviewed":
        require(selected == parts.keys(), "Unreferenced component")
    root = {"type": "application", "bom-ref": "dcr", "name": PRODUCT + " " + scope, "version": VERSION,
            "properties": [{"name": "dcr:sourceCommit", "value": commit}]}
    for archive, sha in archives.items():
        if scope == "Reviewed" or archive == PREFIX + scope + ".zip":
            root["properties"].append({"name": "dcr:archive", "value": f"{sha}  {archive}"})
    return {"bomFormat": "CycloneDX", "specVersion": "1.6", "version": 1,
            "metadata": {"component": root}, "components": [parts[k] for k in sorted(selected)],
            "dependencies": [{"ref": "dcr", "dependsOn": roots}] +
                            [{"ref": k, "dependsOn": deps[k]} for k in sorted(selected)],
            "compositions": [{"aggregate": "incomplete", "assemblies": ["dcr"]}]}


def write_zip(path, data):
    data[MANIFEST] = "".join(f"{digest(data[k])}  {k}\n" for k in sorted(data)).encode()
    write_archive(path, data)
    with ZipFile(path) as z:
        hashes(z, MANIFEST)
    print(digest(path.read_bytes()), path.name)


def generate(args, stack, tmp):
    require(re.fullmatch("[0-9a-f]{40}", args.commit), "Use a full public commit ID")
    packages = {k: args.packages / (PREFIX + k + ".zip") for k in LABELS}
    zips = {k: stack.enter_context(ZipFile(p)) for k, p in packages.items()}
    inventories = {k: hashes(z, MANIFEST if k.endswith("Source") else "Documentation/SHA256SUMS.txt")
                   for k, z in zips.items()}
    public, corresponding = zips["Public-Source"], zips["Corresponding-Source"]
    files = inventories["Corresponding-Source"]
    portable = inventories["Portable"]
    binary = {"editor": portable["Editor/" + BINS["editor"]], "sdl": portable["Editor/SDL3.dll"],
              "player": portable["Editor/TemplateDesign.dsn/" + BINS["player"]]}
    archives = {p.name: digest(p.read_bytes()) for p in packages.values()}
    receipt = {"product": PRODUCT, "version": VERSION, "commit": args.commit, "archives": archives,
               "binaries": {BINS[k]: v for k, v in binary.items()},
               "gitFilesInBothSources": check_source(public, files, args.commit)}
    for label in ("Portable", "Player"):
        inv = inventories[label]
        roles = {n: r for r, n in BINS.items()}
        paths = {n: roles[Path(n).name] for n in inv if n.lower().endswith((".exe", ".dll"))}
        require(len(paths) == (6 if label == "Portable" else 2)
                and all(inv[n] == binary[r] for n, r in paths.items()), f"Binary inventory: {label}")
        receipt[label] = {"media": check_media(zips[label], inv, label == "Portable"),
                          "sourceNotices": check_notices(inv, inventories["Public-Source"], label == "Portable"),
                          "binaries": paths}
    for n, h in inventories["Public-Source"].items():
        if n.startswith("demos/GalacticExpedition/Adventure.dsn/"):
            rel = n.split("/", 3)[3]
            require(portable[DESIGN + rel] == inventories["Player"][GAME + rel] == h,
                    "Editable and exported demos differ from source: " + rel)
    upstream = json.loads(corresponding.read("Dependency-Source/upstream.json"))
    deps = {k.removeprefix("Dependency-Source/"): h for k, h in files.items() if k.startswith("Dependency-Source/")}
    require({row["file"]: row["sha256"] for row in upstream}
            == {k: h for k, h in deps.items() if k.endswith(".tar.gz")}, "Vendor archive hashes")
    receipt["sourceArchives"] = len(upstream)
    closure = json.loads(corresponding.read("Dependency-Source/target-runtime-closure.json"))
    require(closure["runtimeArchiveSHA256"] == deps["mingw-i686-linked-source.tar.gz"], "Runtime source")
    receipt["linkerComparison"] = (check_linkage(args.build, args.link_log, closure, binary)
                                    if args.build else "Not run. No local linker traces supplied.")
    inspect(packages["Corresponding-Source"], tmp / "mingw.json")
    review = json.loads((tmp / "mingw.json").read_bytes())
    require(not review["nativeSourceBearingLesserOrLibraryGPL"]
            and review["nativeObjectsInspected"] == 95
            and len(review["configuredHeadersWithLesserGPL"]) == 15, "Review MinGW selection")
    controls = json.loads(public.read("scripts/release/excluded-inputs.json"))
    blocked = set(controls["historicalBlobHashes"]) | set(controls["disputedSourceHashes"])
    receipt["exclusionChecks"] = {k: walk(p, blocked, set(controls["disputedSourceNames"]))
                                   for k, p in packages.items()}
    sboms = {"LICENSE": public.read("LICENSE")}
    rows = json.loads(public.read("scripts/release/components.json"))
    for scope in ("Portable", "Player", "Reviewed"):
        data = graph(scope, inventories, args.commit, archives, binary, rows)
        name = scope + ".cdx.json"
        sboms[name] = pretty(data)
        if args.validator:
            (tmp / name).write_bytes(sboms[name])
            subprocess.run([args.validator, "validate", "--input-file", tmp / name, "--input-version",
                            "v1_6", "--fail-on-errors"], check=True)
        print(name, len(data["components"]), "components")
    evidence = {k: public.read(k) for k in public.namelist() if k in
                ("LICENSE", "docs/BUILD.md", "docs/LICENSING-AUDIT.md", "docs/RELEASE-NOTES.md")
                or k.startswith(("docs/audit/", "docs/foss/", "docs/license-audit/notices/"))}
    evidence.update({k: corresponding.read(k) for k in files if k.startswith("Notices/")
                     or (k.startswith("Dependency-Source/") and k.endswith((".md", ".json", ".txt"))
                         and not k.endswith("SHA256SUMS.txt"))})
    for name in portable:
        if name.startswith((DESIGN, "Editor/TemplateDesign.dsn/", "Editor/EditorResources/")) \
                and Path(name).name.startswith(("NOTICE", "LICENSE", "Attribution")):
            evidence["Portable/" + name] = zips["Portable"].read(name)
    evidence["review.json"] = pretty(receipt)
    evidence["mingw-headers.json"] = pretty(review)
    for data in (sboms, evidence):
        data["README.txt"] = (
            f"{PRODUCT} v{VERSION}\nSource commit {args.commit}\n\n"
            "The SBOMs archive contains curated CycloneDX inventories for each runnable kit and a\n"
            "reviewed graph including build tools and dependency sources. Coverage is partial.\n"
            "The first path segment of each evidence reference identifies the distribution ZIP.\n"
            "The Licensing-Evidence archive records source, notice, media and exclusion checks in\n"
            "review.json. Upstream source selections and runtime rebuild records document the\n"
            "dependency inputs inherited from v1.0.0. See the linker comparison for this build.\n"
            "Read the original grants. The Corresponding-Source ZIP supplies matching sources.\n"
        ).encode()
    return {"SBOMs": sboms, "Licensing-Evidence": evidence}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packages", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--validator", type=Path, help="CycloneDX CLI executable")
    parser.add_argument("--build", type=Path, help="Clean -LinkTrace build directory")
    parser.add_argument("--link-log", type=Path, help="Combined PowerShell 7 build output")
    args = parser.parse_args()
    if bool(args.build) != bool(args.link_log):
        parser.error("Supply --build and --link-log together")
    with tempfile.TemporaryDirectory() as work, ExitStack() as stack:
        outputs = generate(args, stack, Path(work))
    paths = {k: args.packages / (PREFIX + k + ".zip") for k in outputs}
    require(not any(p.exists() for p in paths.values()), "Choose a fresh output folder")
    for key, data in outputs.items():
        write_zip(paths[key], data)


if __name__ == "__main__":
    main()
