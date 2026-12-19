"""Check the ForestSAR release without reading any original camera filenames."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from contextlib import ExitStack
import hashlib
import json
import math
from pathlib import Path
import re
from statistics import mean, median
import zipfile

LEVELS = (20, 40, 70, 100)
SPLITS = {"train": (144, 18231, 35106), "val": (18, 2278, 6528), "test": (18, 2272, 3374)}
VISUAL = [6537, 12919, 11301, 11937]
EVAL = [822, 435, 513, 1564]
PUBLISHED = ["15.3", "30.3", "26.5", "27.9"]
CNR_EDGES = [.25, .5, .75, 1, 1.5, 2]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def unique(items):
    result = {x["id"]: x for x in items}
    require(len(result) == len(items), "Duplicate IDs")
    return result


def validate_level(box, split):
    v, base = box["visibility"], box["visibility_initial"]
    require(type(v) is int and type(base) is int and v in LEVELS and base in LEVELS,
            f"Missing or invalid grade on {box['id']}")
    src = box["visibility_source"]
    require(src in ("visual", "imputed", "calibrated"), "Unknown rating source")
    diff = abs(LEVELS.index(v) - LEVELS.index(base))
    require(diff == int(src == "calibrated"), f"Invalid adjustment on {box['id']}")
    ev = box.get("visibility_eval")
    require(ev is None or (split == "test" and ev in LEVELS), "Invalid historical rating")
    return src, base, v, ev


def gray(path):
    import cv2
    import numpy as np
    image = cv2.imdecode(np.frombuffer(path.read_bytes(), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
    require(image is not None and image.shape == (1024, 1280), f"Invalid frame {path}")
    return image


def cnr(image, bbox):
    """Local contrast on the native image, with the centre removed from the ring."""
    import cv2
    import numpy as np
    x, y, w, h = bbox
    left, top, right, bottom = math.floor(x), math.floor(y), math.ceil(x+w), math.ceil(y+h)
    w, h = right-left, bottom-top
    x0, y0 = max(0, left-w), max(0, top-h)
    roi = image[y0:bottom+h, x0:right+w]
    mask = np.ones(roi.shape, dtype=np.uint8)
    mask[top-y0:bottom-y0, left-x0:right-x0] = 0
    mu, sd = cv2.meanStdDev(roi, mask=mask)
    return abs(cv2.mean(image[top:bottom, left:right])[0] - mu.item()) / (sd.item()+1e-6)


def check_yolo(path, boxes):
    rows = [line.split() for line in path.read_text().splitlines() if line.strip()]
    require(len(rows) == len(boxes), f"YOLO count mismatch in {path}")
    for fields, box in zip(rows, boxes):
        x, y, w, h = box["bbox"]
        expected = ((x+w/2)/1280, (y+h/2)/1024, w/1280, h/1024)
        require(len(fields) == 5 and fields[0] == "0" and
                all(abs(float(v)-target) < 1e-6 for v, target in zip(fields[1:], expected)),
                f"YOLO coordinates differ in {path}")


def index_archives(folder, stack, media, contrast):
    """Read members in place, even if the data volume has no room for an extracted copy."""
    parts = [folder/"ForestSAR-annotations.zip"]
    if media or contrast:
        parts.extend(sorted(folder.glob("ForestSAR-images-*.zip")))
    if media:
        parts.extend(sorted(folder.glob("ForestSAR-videos-*.zip")))
    index = {}
    for path in parts:
        z = stack.enter_context(zipfile.ZipFile(path))
        for entry in z.infolist():
            name = entry.filename
            require(name.startswith("ForestSAR/") and ".." not in name.split("/"),
                    f"Unexpected archive member {name}")
            if entry.is_dir():
                continue
            require(name not in index, f"Duplicate member {name}")
            index[name] = z

    def resolve(relative):
        name = "ForestSAR/" + relative.as_posix()
        require(name in index, f"Missing archive member {name}")
        return zipfile.Path(index[name], name)

    return resolve


def verify(root, media=False, contrast=False, archives=False):
    with ExitStack() as stack:
        resolve = index_archives(root, stack, media, contrast) if archives else lambda path: root/path
        check(resolve, media, contrast)


def check(resolve, media, contrast):
    seen, videos = set(), set()
    counts, visual, historical, transitions = Counter(), Counter(), Counter(), Counter()
    sources, sizes = Counter(), Counter()
    bins = [0] * (len(CNR_EDGES) + 1)
    test_groups = load(resolve(Path("annotations/test_groups.json")))
    groups = {row["clip"]: row for row in test_groups}
    require(len(groups) == len(test_groups) == 18, "Invalid test groups")
    for field in ("visibility_group", "cnr_group"):
        require(Counter(r[field] for r in test_groups) == {"low": 6, "medium": 6, "high": 6},
                f"Unbalanced {field}")
    for split, expected in SPLITS.items():
        data = load(resolve(Path("annotations")/f"{split}.json"))
        imgs, boxes, clips = (unique(data[k]) for k in ("images", "annotations", "videos"))
        numbers = len(clips), len(imgs), len(boxes)
        require(numbers == expected, f"Counts for {split}: {numbers}, expected {expected}")
        require([(c["id"], c["name"]) for c in data["categories"]] == [(0, "person")],
                "Expected one class, person (0)")
        frames, labels = defaultdict(list), defaultdict(list)
        for i, row in imgs.items():
            vid = row["video_id"]
            require(vid in clips, f"Missing clip for {i}")
            name = clips[vid]["name"]
            require(re.fullmatch(r"FS_\d{4}", name) and re.fullmatch(
                re.escape(name) + r"/frame_\d{6}\.jpg", row["file_name"]), "Unexpected path")
            require((row["width"], row["height"]) == (1280, 1024), "Invalid dimensions")
            frames[vid].append(row)
        for a, box in boxes.items():
            i = box["image_id"]
            require(type(a) is int and a > 0 and i in imgs and box["category_id"] == 0,
                    f"Invalid annotation {a}")
            x, y, w, h = box["bbox"]
            require(min(x, y) >= 0 and min(w, h) > 0 and x+w <= 1280.00001 and y+h <= 1024.00001,
                    f"Out-of-bounds annotation {a}")
            require(math.isclose(box["area"], w*h, rel_tol=1e-5, abs_tol=.001), f"Area on {a}")
            sizes["S" if w*h < 1024 else "M" if w*h < 9216 else "L"] += 1
            src, initial, v, ev = validate_level(box, split)
            sources[src] += 1
            counts[v] += 1
            if src == "visual":
                visual[v] += 1
            else:
                transitions[(initial, v)] += 1
            if ev is not None:
                historical[ev] += 1
            labels[i].append(box)
        for vid, clip in clips.items():
            name = clip["name"]
            ratings, values = [], []
            rows = sorted(frames[vid], key=lambda r: r["frame_id"])
            require(rows and name not in videos, "Repeated or empty clip")
            videos.add(name)
            require(clip["file_name"] == name+".mp4" and clip["length"] == len(rows),
                    "Video reference or length mismatch")
            if media:
                mp4 = resolve(Path("videos")/split/clip["file_name"])
                require(mp4.is_file(), f"Missing video {mp4}")
                size = (mp4.root.getinfo(mp4.at).file_size if isinstance(mp4, zipfile.Path)
                        else mp4.stat().st_size)
                require(size > 0, f"Empty video {mp4}")
            for j, row in enumerate(rows):
                path = row["file_name"]
                require(path == f"{name}/frame_{j+1:06d}.jpg" and row["frame_id"] == j,
                        f"Frame index mismatch on {path}")
                dense = row["video_frame_index"]
                require(0 <= dense < clip["frame_count"] and
                        math.isclose(row["timestamp_sec"], dense / clip["fps"], abs_tol=1e-6),
                        f"Invalid video offset on {path}")
                if j:
                    require(dense-rows[j-1]["video_frame_index"] == 30, "Nonuniform sampling")
                group = labels[row["id"]]
                ratings.extend(b["visibility_eval"] for b in group if b.get("visibility_eval") is not None)
                if media:
                    check_yolo(resolve((Path("labels")/split/path).with_suffix(".txt")), group)
                if contrast or media:
                    image = gray(resolve(Path("images")/split/path))
                    digest = hashlib.sha256(image).digest()
                    if split == "train":
                        seen.add(digest)
                    else:
                        require(digest not in seen, "Identical train and held-out pixels")
                    if contrast:
                        for box in group:
                            value = cnr(image, box["bbox"])
                            bins[bisect_left(CNR_EDGES, value)] += 1
                            values.append(value)
            if split == "test":
                reference = groups[name]
                require(len(ratings) == reference["visibility_eval_n"] and
                        math.isclose(mean(ratings), reference["visibility_eval_mean"], abs_tol=1e-6),
                        f"Historical visibility mismatch for {name}")
                if contrast:
                    require(len(values) == reference["instances"] and
                            math.isclose(median(values), reference["cnr_median"], abs_tol=1e-6),
                            f"CNR mismatch for {name}")
        print(split, *numbers, "clips / images / instances")
    require([visual[g] for g in LEVELS] == VISUAL, "Visual label counts changed")
    require([historical[g] for g in LEVELS] == EVAL, "Historical test ratings changed")
    require([sizes[k] for k in "SML"] == [11837, 32730, 441], "Size counts changed")
    require(sum(transitions.values()) == 2314, "Missing imputation records")
    require([counts[v] for v in LEVELS] == [6908, 13659, 11906, 12535], "Changed release counts")
    expected_moves = [[371, 67, 0, 0], [0, 673, 193, 0], [0, 0, 412, 410], [0, 0, 0, 188]]
    require([[transitions[g, h] for h in LEVELS] for g in LEVELS] == expected_moves,
            "Reassignment matrix changed")
    pct = [f"{100*counts[g]/45008:.1f}" for g in LEVELS]
    require(pct == PUBLISHED, f"Check displayed percentages: {pct}")
    print("Levels", LEVELS, "counts", [counts[g] for g in LEVELS], "percent", pct)
    print("Sources", dict(sources))
    print("Uncertain rows, initial by released level in ascending order")
    for g in LEVELS:
        print(g, [transitions[g, h] for h in LEVELS])
    if contrast:
        require(bins == [6440, 8507, 9618, 7950, 7994, 2836, 1663], f"Unexpected CNR bins {bins}")
        print("CNR histogram", bins, "at upper bounds", CNR_EDGES, "and above")
        print("CNR <= 0.5", sum(bins[:2]), "of 45008 boxes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--media", action="store_true", help="Check videos exist, decode JPEGs and compare YOLO")
    parser.add_argument("--cnr", action="store_true", help="Recompute local contrast from every sampled frame")
    parser.add_argument("--archives", action="store_true", help="Read ZIPs directly from the download directory")
    args = parser.parse_args()
    verify(args.root, args.media, args.cnr, args.archives)
