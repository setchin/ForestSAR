"""Preview a short run of annotated 1 fps frames from a public clip."""
import argparse
import json
from pathlib import Path
import re

import cv2
import numpy as np

COLORS = {20: (68, 113, 255), 40: (22, 193, 255), 70: (116, 230, 130), 100: (255, 218, 68)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--split", choices=["train", "val", "test"], default="test")
    p.add_argument("--clip", help="Public clip ID, or omit to select a clip with people")
    p.add_argument("--start", type=int, help="One-based JPEG number")
    p.add_argument("--frames", type=int, choices=range(1, 7), default=3)
    p.add_argument("--out", type=Path, default=Path("preview.png"))
    a = p.parse_args()
    data = json.loads((a.root/"annotations"/(a.split+".json")).read_text(encoding="utf8"))
    by_image = {}
    for b in data["annotations"]:
        by_image.setdefault(b["image_id"], []).append(b)
    rows = sorted(data["images"], key=lambda r: r["file_name"])
    if not a.clip:
        a.clip = next(r["file_name"].split("/")[0] for r in rows if r["id"] in by_image)
    if not re.fullmatch(r"FS_\d{4}", a.clip):
        p.error("Invalid public clip ID")
    rows = [r for r in rows if r["file_name"].startswith(a.clip+"/")]
    if not rows or (a.start is not None and not 1 <= a.start <= len(rows)):
        p.error("Clip or start index outside this split")
    start = (a.start - 1 if a.start else
             next((i for i, r in enumerate(rows) if r["id"] in by_image), 0))
    panels = []
    for r in rows[start:start+a.frames]:
        path = a.root/"images"/a.split/r["file_name"]
        image = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError(f"Unreadable frame {path}")
        for box in by_image.get(r["id"], []):
            x, y, w, h = [int(round(v)) for v in box["bbox"]]
            grade = box["visibility"]
            color = COLORS[grade]
            cv2.rectangle(image, (x, y), (x+w, y+h), color, 3)
            label = str(grade) + ("*" if box["visibility_source"] != "visual" else "")
            pos = (min(x, image.shape[1]-100), max(28, y-8))
            for outline, width in [((0, 0, 0), 6), (color, 2)]:
                cv2.putText(image, label, pos, cv2.FONT_HERSHEY_SIMPLEX, 1, outline, width, cv2.LINE_AA)
        panel = cv2.copyMakeBorder(image, 60, 0, 2, 2, cv2.BORDER_CONSTANT)
        title = f"{a.clip}   /   {path.stem}   /   {r['timestamp_sec']:.3f} s"
        cv2.putText(panel, title, (20, 42), cv2.FONT_HERSHEY_SIMPLEX, 1, (240, 240, 240), 2)
        panels.append(panel)
    ok, out = cv2.imencode(".png", np.hstack(panels))
    if not ok:
        raise OSError("Preview encoding failed")
    out.tofile(a.out)
    print(a.out, "An asterisk indicates an imputed or calibrated grade.")


if __name__ == "__main__":
    main()
