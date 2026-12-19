"""Fetch verified public files or validate an existing download offline."""
from pathlib import Path
import argparse
from release_files import read_catalog, sha256


def retrieve(file_id, dest):
    import gdown
    result = gdown.download(id=file_id, output=str(dest), use_cookies=False, resume=True)
    if not result or not dest.is_file():
        raise OSError("Drive transfer failed. Check availability and try again.")


def process(root, name, info, offline=False):
    path = root/name
    if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("Refusing an unsafe destination")
    if path.exists():
        if not path.is_file() or sha256(path) != info["sha256"]:
            raise ValueError(f"Existing file does not match. Inspect it before retrying: {name}")
        print("OK", name)
        return
    if offline:
        raise FileNotFoundError(path)
    if not info.get("id"):
        raise ValueError(f"Pending publication: {name}")
    path.parent.mkdir(exist_ok=True, parents=True)
    tmp = path.with_name(path.name+".part")
    if tmp.is_symlink():
        raise ValueError("Refusing a linked partial file")
    retrieve(info["id"], tmp)
    if sha256(tmp) != info["sha256"]:
        raise ValueError(f"Checksum failed for {name}. Inspect the .part file.")
    tmp.replace(path)
    print("Verified", name)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle", choices=["weights", "dataset"])
    p.add_argument("--output", type=Path, default=Path("downloads"))
    p.add_argument("--file", action="append", help="Select a catalog filename. May be repeated.")
    p.add_argument("--verify-only", action="store_true")
    p.add_argument("--list", action="store_true")
    args = p.parse_args()
    items = read_catalog()[args.bundle]
    names = args.file or sorted(items)
    for name in names:
        if name not in items:
            p.error("Unknown file: " + name)
    if args.list:
        for name in names:
            print(name, items[name]["sha256"], "available" if items[name].get("id") else "pending")
        return
    root = args.output/args.bundle
    if root.is_symlink():
        p.error("Choose a regular output directory")
    if not args.verify_only and any(not items[k].get("id") and not (root/k).exists() for k in names):
        p.error("This selection has pending uploads. List available files with --list.")
    for name in names:
        process(root, name, items[name], args.verify_only)


if __name__ == "__main__":
    main()
