"""Run fresh single-frame inference on the 18 ForestSAR test clips."""
import argparse
import gzip
import json
import os
import re
from pathlib import Path
import tempfile

import torch
from safetensors.torch import load_file
from ultralytics import YOLO
from ultralytics.models.yolo.detect.val import DetectionValidator
from ultralytics.nn.tasks import DetectionModel
import yaml


def build_detector(name, weights):
    # Construct the one-class network from the installed architecture YAML.
    net = DetectionModel(name + ".yaml", ch=3, nc=1, verbose=False)
    state = load_file(weights / (name + ".safetensors"))
    net.load_state_dict(state, strict=True)
    net = net.float().eval()
    for key, tensor in net.state_dict().items():
        if not torch.equal(tensor, state[key].to(tensor.dtype)):
            raise ValueError(f"Reload mismatch for {key}")
    detector = YOLO(name + ".yaml", task="detect", verbose=False)
    detector.model = net
    return detector


def run_clip(detector, root, work, clip, ids, device):
    """Record every input, including frames that receive no detections."""
    seen = []
    shapes = set()

    class AuditValidator(DetectionValidator):
        def preprocess(self, batch):
            batch = super().preprocess(batch)
            seen.extend(Path(path).resolve() for path in batch["im_file"])
            shapes.add(tuple(batch["img"].shape[1:]))
            return batch

    split = f"images/test/{clip}"
    cfg = work / (clip + ".yaml")
    cfg.write_text(yaml.safe_dump(dict(path=str(root), train="images/train", val=split,
                                       test=split, names={0: "person"})), encoding="utf8")
    detector.val(validator=AuditValidator, data=str(cfg), split="test", imgsz=640, rect=True,
                 batch=32, workers=0, max_det=100, conf=.001, iou=.7, half=False, device=device,
                 plots=False, save_json=True, project=str(work), name=clip, exist_ok=True, verbose=False)
    if sorted(seen) != sorted((root / split / f).resolve() for f in ids):
        raise ValueError(f"Input coverage mismatch for {clip}")
    if shapes != {(3, 544, 672)}:
        raise ValueError(f"Unexpected input dimensions {shapes}")
    results = work / clip / "predictions.json"
    # Ultralytics skips the JSON file when a whole clip has zero predictions.
    rows = json.loads(results.read_text(encoding="utf8")) if results.exists() else []
    for row in rows:
        if row["category_id"] != 1:
            raise ValueError("Expected a single class in the Ultralytics export")
        # Frame filenames repeat across clips. Resolve IDs within the current clip.
        yield dict(image_id=ids[row["file_name"]], category_id=0, bbox=row["bbox"], score=row["score"])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path, help="Extracted ForestSAR data root")
    p.add_argument("weights", type=Path, help="Directory containing the selected safetensors file")
    p.add_argument("--model", choices=["yolov8n", "yolo26n"], required=True)
    p.add_argument("--device", default="0", help="Ultralytics device, for example 0 or cpu")
    p.add_argument("--output", type=Path, required=True, help="New COCO predictions file ending in .json.gz")
    args = p.parse_args()
    if not args.output.name.endswith(".json.gz") or os.path.lexists(args.output):
        p.error("Choose a new .json.gz file separate from the archived detections")
    root = args.root.resolve()
    gt = json.loads((root / "annotations" / "test.json").read_text(encoding="utf8"))
    clips = {}
    for image in gt["images"]:
        clip, filename = image["file_name"].split("/")
        if not re.fullmatch(r"FS_[0-9]{4}/frame_[0-9]{6}\.jpg", image["file_name"]):
            raise ValueError("Invalid image path")
        clips.setdefault(clip, {})[filename] = image["id"]
    all_ids = [i for mapping in clips.values() for i in mapping.values()]
    if len(clips) != 18 or len(gt["images"]) != 2272 or len(set(all_ids)) != 2272:
        raise ValueError("Expected 2,272 distinct test frames in 18 clips")
    detector = build_detector(args.model, args.weights)
    predictions = []
    with tempfile.TemporaryDirectory() as tmp:
        for clip, ids in sorted(clips.items()):
            predictions.extend(run_clip(detector, root, Path(tmp).resolve(), clip, ids, args.device))
            print(f"Scored {clip} ({len(ids)} frames)", flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(args.output, "xt", encoding="utf8") as f:
        json.dump(predictions, f, allow_nan=False)
    print(f"Saved {len(predictions)} detections for 2,272 frames to {args.output}")


if __name__ == "__main__":
    main()
