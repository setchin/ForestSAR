"""Import the two verified Drive reports. Only file IDs in the release inventory are accepted."""
import argparse
import json
from pathlib import Path
import re
from release_files import ROOT, CATALOG, read_catalog, validate, make_table, checksums

ROW = re.compile(r"- \[([A-Za-z0-9_./-]+)\]\(https://drive\.google\.com/file/d/([A-Za-z0-9_-]+)/view\) SHA256: ([a-f0-9]{64})")
START, END = "<!-- begin-files -->", "<!-- end-files -->"


def attach(items, report):
    matched = {}
    for line in report.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        row = ROW.fullmatch(line.strip())
        if not row:
            raise ValueError("Expected a verified file-link report from the Drive uploader")
        name, fid, digest = row.groups()
        if name in matched or name not in items or items[name]["sha256"] != digest:
            raise ValueError(f"Unexpected, repeated or changed artifact {name}")
        matched[name] = fid
    if matched.keys() != items.keys():
        raise ValueError(f"Missing entries: {sorted(items.keys()-matched.keys())}")
    for name, fid in matched.items():
        items[name]["id"] = fid


def render(catalog):
    validate(catalog)
    doc = ROOT/"docs"/"downloads.md"
    text = doc.read_text(encoding="utf8")
    if text.count(START) != 1 or text.count(END) != 1:
        raise ValueError("Missing or duplicate download markers")
    start, end = text.index(START)+len(START), text.index(END)
    if end < start:
        raise ValueError("Out-of-order download markers")
    content = text[:start] + "\n\n" + make_table(catalog) + "\n\n" + text[end:]
    return {doc: content, CATALOG: json.dumps(catalog, indent=2, sort_keys=True)+"\n",
            ROOT/"release"/"SHA256SUMS": checksums(catalog)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for kind in ("dataset", "weights"):
        p.add_argument("--"+kind, type=Path, help="Verified Markdown report for this bundle")
    p.add_argument("--write", action="store_true", help="Update the local catalog and download table")
    p.add_argument("--check", action="store_true", help="Fail if generated files are stale")
    args = p.parse_args()
    if args.write and args.check:
        p.error("Choose either --write or --check")
    catalog = read_catalog()
    for kind, items in catalog.items():
        path = getattr(args, kind)
        if path:
            attach(items, path.read_text(encoding="utf-8-sig"))
    stale = []
    for path, value in render(catalog).items():
        if not path.exists() or value != path.read_text(encoding="utf8"):
            stale.append(str(path.relative_to(ROOT)))
            if args.write:
                path.write_text(value, encoding="utf8", newline="\n")
    if args.check and stale:
        p.error("Out of date: " + ", ".join(stale))
    print("Updated" if args.write else "Would update", ", ".join(stale) or "nothing")


if __name__ == "__main__":
    main()
