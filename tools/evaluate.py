"""Evaluate ForestSAR COCO detections on all test images, including empty frames."""
import argparse
import contextlib
import csv
import gzip
import io
import json
import math
from pathlib import Path

PAPER = Path(__file__).resolve().parents[1] / "benchmarks" / "paper.csv"


def predictions(path, ids):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8-sig") as f:
        rows = json.load(f)
    if not isinstance(rows, list):
        raise ValueError("Provide a JSON array of COCO detections.")
    for i, row in enumerate(rows):
        if row["image_id"] not in ids or row["category_id"] != 0:
            raise ValueError(f"Unknown image or category at prediction {i}")
        box = row["bbox"]
        if (len(box) != 4 or min(box[2:]) < 0 or
                not all(math.isfinite(x) for x in [*box, row["score"]])):
            raise ValueError(f"Invalid COCO xywh box or score at prediction {i}")
    return rows


def score(gt, dt, ids):
    from pycocotools.cocoeval import COCOeval
    if not ids:
        raise ValueError("Refusing an empty evaluation split")
    with contextlib.redirect_stdout(io.StringIO()):
        ev = COCOeval(gt, dt, "bbox")
        ev.params.imgIds = sorted(ids)
        ev.params.maxDets = [1, 10, 100]
        ev.evaluate()
        ev.accumulate()
        ev.summarize()
    metrics = {"ap50": 1, "ap75": 2, "ap": 0, "ar100": 8, "small": 3, "medium": 4, "large": 5}
    return {name: round(100*float(ev.stats[i]), 2) if ev.stats[i] >= 0 else None
            for name, i in metrics.items()}


def group_ids(gt, path):
    """Pool all target images from six complete clips for each condition."""
    doc = json.loads(path.read_text(encoding="utf8"))
    rows = doc if isinstance(doc, list) else doc.get("clips", doc.get("groups", []))
    by_name = {r["clip"]: r for r in rows}
    clips = {v["file_name"].split("/")[0] for v in gt.imgs.values()}
    if len(rows) != 18 or set(by_name) != clips:
        raise ValueError("Expected a group assignment for every test clip")
    for metric in ("visibility", "cnr"):
        for level in ("low", "medium", "high"):
            group = {name for name, r in by_name.items()
                     if str(r[metric+"_group"]).lower() == level}
            if len(group) != 6:
                raise ValueError(f"Expected six clips for {metric} {level}")
            yield metric+"_"+level, [i for i, img in gt.imgs.items()
                                    if img["file_name"].split("/")[0] in group]


def evaluate(annotation, prediction, groups=None):
    from pycocotools.coco import COCO
    with contextlib.redirect_stdout(io.StringIO()):
        gt = COCO(str(annotation))
        if (len(gt.anns) != len(gt.dataset["annotations"]) or
                any(a <= 0 for a in gt.anns) or len(gt.imgs) != len(gt.dataset["images"])):
            raise ValueError("Expected unique image IDs and positive, unique annotation IDs")
        items = predictions(prediction, gt.imgs)
        if items:
            dt = gt.loadRes(items)
        else:
            dt = COCO()
            dt.dataset = {"images": gt.dataset["images"], "categories": gt.dataset["categories"],
                          "annotations": []}
            dt.createIndex()
    scores = score(gt, dt, gt.imgs)
    if groups:
        for group, ids in group_ids(gt, groups):
            scores[group] = score(gt, dt, ids)["ap"]
    return scores


def main():
    with PAPER.open(encoding="utf-8") as f:
        rows = {r["model"]: r for r in csv.DictReader(f)}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--conditions", action="store_true")
    parser.add_argument("--compare", choices=rows, help="Compare to the paper's Table 2")
    args = parser.parse_args()
    ann = args.root/"annotations"
    result = evaluate(ann/"test.json", args.predictions,
                      ann/"test_groups.json" if args.conditions else None)
    print(json.dumps(result, indent=2))
    if args.compare:
        diff = {m: round(result[m] - float(rows[args.compare][m]), 2)
                for m in ("ap50", "ap75", "ap", "ar100")}
        print("Difference in percentage points from Table 2", diff)
        if any(diff.values()):
            raise SystemExit(1)


if __name__ == "__main__":
    main()
