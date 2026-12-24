"""Small, offline checks for the release tools. No downloaded research data required."""
from collections import Counter
from contextlib import ExitStack
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"tools"))
import download
import evaluate
import release_files
import reproduce
import update_links
from verify_dataset import cnr, validate_level, check_yolo, index_archives, load, LEVELS


class Dataset(unittest.TestCase):
    def test_read_without_extraction(self):
        with tempfile.TemporaryDirectory() as d, ExitStack() as stack:
            folder = Path(d)
            name = "ForestSAR/annotations/test.json"
            with zipfile.ZipFile(folder/"ForestSAR-annotations.zip", "w") as archive:
                archive.writestr(name, '{"images":[]}')
                archive.writestr("ForestSAR/labels/test/FS_0001/frame_000001.txt", "")
            resolve = index_archives(folder, stack, False, False)
            self.assertEqual(load(resolve(Path("annotations/test.json"))), {"images": []})
            check_yolo(resolve(Path("labels/test/FS_0001/frame_000001.txt")), [])
            with self.assertRaises(ValueError):
                resolve(Path("annotations/train.json"))
            with zipfile.ZipFile(folder/"ForestSAR-images-test.zip", "w") as archive:
                archive.writestr(name, "duplicate")
            with self.assertRaises(ValueError):
                index_archives(folder, stack, True, False)

    def test_adjacent_only(self):
        for i, level in enumerate(LEVELS):
            for j, initial in enumerate(LEVELS):
                for source in ("visual", "imputed", "calibrated"):
                    ann = dict(id=7, visibility=level, visibility_initial=initial,
                               visibility_source=source, visibility_eval=None)
                    if abs(i-j) == int(source == "calibrated"):
                        self.assertEqual(validate_level(ann, "train")[2], level)
                    else:
                        with self.assertRaises(ValueError):
                            validate_level(ann, "train")
        ann.update(visibility_source="visual", visibility_eval=70)
        with self.assertRaises(ValueError):
            validate_level(ann, "val")
        ann.update(visibility=None)
        with self.assertRaises(ValueError):
            validate_level(ann, "test")

    def test_cnr_crops(self):
        image = np.arange(144, dtype=np.uint8).reshape(12, 12)
        for x, y in [(0, 0), (4, 6), (9, 9)]:
            ring = [int(image[j, i]) for j in range(max(y-3, 0), min(12, y+6))
                    for i in range(max(x-3, 0), min(12, x+6))
                    if not (y <= j < y+3 and x <= i < x+3)]
            expected = abs(np.mean(image[y:y+3, x:x+3])-np.mean(ring))/(np.std(ring)+1e-6)
            self.assertAlmostEqual(cnr(image, [x+.1, y+.1, 2.8, 2.8]), expected)

    def test_coarse_and_empty_labels(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"labels.txt"
            path.write_text("0 0.5 0.5 1 1\n")
            check_yolo(path, [{"bbox": [0, 0, 1280, 1024]}])
            with self.assertRaises(ValueError):
                check_yolo(path, [])
            path.write_text("")
            check_yolo(path, [])


class Scoring(unittest.TestCase):
    def test_clip_groups(self):
        levels = ("low", "medium", "high")
        groups = [{"clip": f"FS_{i:04}", "visibility_group": levels[i//6],
                   "cnr_group": levels[i%3]} for i in range(18)]
        gt = {"images": [{"id": i, "file_name": f"FS_{i:04}/frame_000001.jpg"} for i in range(18)],
              "categories": [{"name": "person", "id": 0}],
              "annotations": [{"id": i+1, "category_id": 0, "image_id": i,
                               "bbox": [5, 5, 20, 20], "area": 400, "iscrowd": 0} for i in range(18)]}
        pred = [dict(image_id=i, category_id=0, bbox=[5, 5, 20, 20], score=.8) for i in range(6)]
        with tempfile.TemporaryDirectory() as d:
            ann, det, path = (Path(d)/n for n in ("test.json", "results.json", "groups.json"))
            for file, doc in [(ann, gt), (det, pred), (path, groups)]:
                file.write_text(json.dumps(doc))
            result = evaluate.evaluate(ann, det, path)
            self.assertEqual(result["visibility_low"], 100)
            self.assertEqual(result["visibility_high"], 0)
            self.assertEqual(result["cnr_low"], result["cnr_high"])
            self.assertEqual(result["cnr_medium"], 33.66)
            path.write_text(json.dumps(groups[:-1]))
            with self.assertRaises(ValueError):
                evaluate.evaluate(ann, det, path)

    def test_empty_targets_and_positive_ids(self):
        gt = {"images": [{"id": i, "file_name": f"FS_{i:04}/frame_000001.jpg"} for i in (1, 2)],
              "categories": [{"name": "person", "id": 0}],
              "annotations": [{"id": 10, "category_id": 0, "image_id": 2, "bbox": [5, 5, 20, 20],
                               "area": 400, "iscrowd": 0}]}
        with tempfile.TemporaryDirectory() as d:
            ann, det = Path(d)/"test.json", Path(d)/"det.json.gz"
            ann.write_text(json.dumps(gt))
            def result(rows):
                with gzip.open(det, "wt") as f:
                    json.dump(rows, f)
                return evaluate.evaluate(ann, det)["ap50"]
            tp = dict(image_id=2, category_id=0, bbox=[5, 5, 20, 20], score=.8)
            self.assertEqual(result([tp]), 100)
            self.assertEqual(result([dict(tp, image_id=1, score=.95), tp]), 50)
            self.assertEqual(result([]), 0)
            with self.assertRaises(ValueError):
                result([dict(tp, image_id=3)])
            gt["annotations"][0]["id"] = 0
            ann.write_text(json.dumps(gt))
            with self.assertRaises(ValueError):
                result([tp])

    def test_all_nine(self):
        with (ROOT/"benchmarks"/"paper.csv").open() as f:
            paper = {x["model"]: x for x in csv.DictReader(f)}
        with (ROOT/"benchmarks"/"rescored.csv").open() as f:
            replay = {x["model"]: x for x in csv.DictReader(f)}
        self.assertEqual(len(paper), 9)
        self.assertEqual(paper.keys(), replay.keys())
        for k in paper:
            measured = {key: float(replay[k][col]) for col, key in reproduce.METRICS.items()}
            self.assertFalse(reproduce.compare(measured, replay[k]))
            measured["cnr_low"] += .01
            self.assertEqual(list(reproduce.compare(measured, replay[k])), ["CL"])
            for m, n in zip(("ap50", "ap75", "ap", "ar100"), ("AP50", "AP75", "AP50_95", "AR100")):
                self.assertEqual(float(paper[k][m]), float(replay[k][n]))


class Publication(unittest.TestCase):
    def test_links_bound_to_files(self):
        checksum = "a"*64
        report = f"- [models.json](https://drive.google.com/file/d/FILE_ID_123456/view) SHA256: {checksum}\n"
        items = {"models.json": {"sha256": checksum}}
        for bad in ["", report+report, report.replace(checksum, "b"*64),
                    report.replace("models.json", "elsewhere.json"), report.replace("google.com", "example.org")]:
            with self.assertRaises(ValueError):
                update_links.attach(items, bad)
        update_links.attach(items, report)
        self.assertEqual(items["models.json"]["id"], "FILE_ID_123456")

    def test_download_hash_and_path_safety(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            obj = {"sha256": hashlib.sha256(b"release").hexdigest(), "id": "FILE_ID_123456"}
            with patch.object(download, "retrieve", side_effect=lambda _, dst: dst.write_bytes(b"bad")):
                with self.assertRaises(ValueError):
                    download.process(root, "demo.zip", obj)
            self.assertFalse((root/"demo.zip").exists())
            with patch.object(download, "retrieve", side_effect=lambda _, dst: dst.write_bytes(b"release")):
                download.process(root, "demo.zip", obj)
            download.process(root, "demo.zip", obj, True)
            with self.assertRaises(ValueError):
                download.process(root, "../outside", obj)

    def test_catalog(self):
        items = release_files.read_catalog()
        self.assertEqual(sum(k.endswith(".safetensors") for k in items["weights"]), 9)
        self.assertEqual(sum(k.endswith(".zip") for k in items["dataset"]), 12)
        for path, data in update_links.render(items).items():
            self.assertEqual(path.read_text(encoding="utf8"), data)
        for kind, files in items.items():
            ids = Counter(bool(x.get("id")) for x in files.values())
            self.assertEqual(len(ids), 1, f"Partial links in {kind}")

    def test_download_tables_cover_every_file_once(self):
        items = release_files.read_catalog()
        tables = release_files.make_table(items)
        for kind, files in items.items():
            section = tables.split("## " + kind.title() + "\n", 1)[1].split("\n## ", 1)[0]
            rows = [line for line in section.splitlines() if line.startswith("| `")]
            self.assertEqual(len(rows), len(files))
            for name, entry in files.items():
                matches = [line for line in rows if line.startswith(f"| `{name}` |")]
                self.assertEqual(len(matches), 1)
                if entry.get("id"):
                    self.assertIn(f"https://drive.google.com/file/d/{entry['id']}/view", matches[0])
                else:
                    self.assertIn("Pending upload", matches[0])


if __name__ == "__main__":
    unittest.main()
