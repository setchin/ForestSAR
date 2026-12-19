"""Recompute Table 2 and the condition scores from the released test predictions."""
import argparse
import csv
from pathlib import Path
from evaluate import PAPER, evaluate

METRICS = {
    "AP50": "ap50", "AP75": "ap75", "AP50_95": "ap", "AR100": "ar100",
    "S": "small", "M": "medium", "L": "large",
    "VL": "visibility_low", "VM": "visibility_medium", "VH": "visibility_high",
    "CL": "cnr_low", "CM": "cnr_medium", "CH": "cnr_high",
}


def compare(result, expected):
    return {col: (result[key], float(expected[col])) for col, key in METRICS.items()
            if result[key] != float(expected[col])}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path, help="Extracted ForestSAR dataset root")
    p.add_argument("weights", type=Path, help="Weights directory containing predictions/")
    with PAPER.with_name("rescored.csv").open(encoding="utf8") as f:
        rows = {r["model"]: r for r in csv.DictReader(f)}
    p.add_argument("--model", action="append", choices=rows, help="Select a model. May be repeated.")
    a = p.parse_args()
    ann = a.root/"annotations"
    failed = []
    for name in a.model or rows:
        result = evaluate(ann/"test.json", a.weights/"predictions"/(name+".json.gz"),
                          ann/"test_groups.json")
        diffs = compare(result, rows[name])
        if diffs:
            failed.append(name)
            print(name, "differences (measured, reference)", diffs, flush=True)
        else:
            print(name, "OK", len(METRICS), "metrics, AP50:95", result["ap"], flush=True)
    if failed:
        raise SystemExit("Check the results for " + ", ".join(failed))


if __name__ == "__main__":
    main()
