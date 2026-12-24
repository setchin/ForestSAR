"""Shared file catalog for the two independently distributed ForestSAR bundles."""
import hashlib
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT/"release"/"files.json"
DRIVE_ID = re.compile(r"^[A-Za-z0-9_-]{10,180}$")
SAFE_PATH = re.compile(r"^[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)?$")


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def validate(catalog):
    if set(catalog) != {"dataset", "weights"}:
        raise ValueError("Expected a dataset and a weights section")
    seen = set()
    for kind, items in catalog.items():
        if not isinstance(items, dict) or not items:
            raise ValueError(f"No {kind} entries")
        for name, meta in items.items():
            if not SAFE_PATH.fullmatch(name) or any(x.startswith(".") for x in name.split("/")):
                raise ValueError(f"Unsafe release path {name!r}")
            if set(meta) - {"sha256", "bytes", "id"}:
                raise ValueError("Unknown file metadata")
            if not re.fullmatch("[0-9a-f]{64}", meta["sha256"]):
                raise ValueError(f"Invalid digest for {name}")
            if "bytes" in meta and (type(meta["bytes"]) is not int or meta["bytes"] <= 0):
                raise ValueError("Invalid file size")
            fid = meta.get("id")
            if fid is not None:
                if not DRIVE_ID.fullmatch(fid) or fid in seen:
                    raise ValueError("Invalid or duplicate Drive ID")
                seen.add(fid)
    return catalog


def read_catalog():
    return validate(json.loads(CATALOG.read_text(encoding="utf8")))


def make_table(catalog):
    lines = []
    sections = {
        "dataset": [
            ("Annotations", lambda name: name == "ForestSAR-annotations.zip"),
            ("Images", lambda name: name.startswith("ForestSAR-images-")),
            ("Videos", lambda name: name.startswith("ForestSAR-videos-")),
            ("Dataset metadata", lambda name: True),
        ],
        "weights": [
            ("Checkpoints", lambda name: name.endswith(".safetensors")),
            ("Predictions", lambda name: name.startswith("predictions/")),
            ("Model tools and metadata", lambda name: True),
        ],
    }
    for kind, groups in sections.items():
        lines += ["## " + kind.title(), ""]
        remaining = dict(catalog[kind])
        for heading, matches in groups:
            names = sorted(name for name in remaining if matches(name))
            if not names:
                continue
            lines += ["### " + heading, "", "| File | Size | Google Drive |", "|:--|--:|:--|"]
            for name in names:
                info = remaining.pop(name)
                fid = info.get("id")
                link = f"[Download](https://drive.google.com/file/d/{fid}/view)" if fid else "Pending upload"
                size = "—"
                if "bytes" in info:
                    n = info["bytes"]
                    size = f"{n / 1e6:,.2f} MB" if n >= 1e6 else f"{n:,} B"
                lines.append(f"| `{name}` | {size} | {link} |")
            lines.append("")
    return "\n".join(lines).rstrip()


def checksums(catalog):
    return "".join(f"{info['sha256']}  {kind}/{name}\n" for kind in ("dataset", "weights")
                   for name, info in sorted(catalog[kind].items()))
