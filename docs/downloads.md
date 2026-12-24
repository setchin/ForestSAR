# Downloads

[Dataset layout](dataset.md) · [Weights and predictions](weights.md) · [File catalog](../release/files.json) · [SHA-256 checksums](../release/SHA256SUMS)

Download individual files from Google Drive or use the Python commands below. The [dataset](#dataset) is 28.97 GB and the [weights and predictions](#weights) are 1.38 GB. Both can be downloaded without signing in. Please review the [licence](../LICENSE) before use.

## Which files do I need?

- **Read the labels** — Start with `ForestSAR-annotations.zip`. It includes COCO JSON, 1 fps YOLO labels, a video frame map, test groups and the visibility summary.
- **Score predictions** — The annotations and the corresponding compressed prediction file are sufficient. The score calculation needs neither a GPU nor the videos.
- **View annotated images** — Add the image archive for the split you want. For training, use every part of the training image set.
- **Work at 30 fps** — Download the corresponding video archives. Each individual ZIP contains complete clips. Extract the ZIPs to the same directory. Do not concatenate the ZIPs.
- **Load a detector** — Download the model's `.safetensors` file, `models.json` and the loader. See [model requirements](weights.md).

## Reproduce one result

From the repository root, run the following commands with Python 3.11. This example downloads only the annotations and the YOLO26-n test predictions (8.26 MB in total). It checks 13 metrics, including **19.02% AP₅₀:₉₅**, using the archived detections.

```bash
python -m pip install -r requirements.txt "gdown>=5.2"
python tools/download.py dataset --file ForestSAR-annotations.zip
python tools/download.py weights --file predictions/yolo26n.json.gz
python -m zipfile -e downloads/dataset/ForestSAR-annotations.zip downloads
python tools/verify_dataset.py downloads/ForestSAR
python tools/reproduce.py downloads/ForestSAR downloads/weights --model yolo26n
```

## Download and check integrity

The helper can list files without contacting Drive. Use Python 3.11 or later. Install `gdown` for online downloads. Replace `/data/downloads` with a writable directory on your system.

```bash
python tools/download.py dataset --list
python -m pip install "gdown>=5.2"
python tools/download.py dataset --output /data/downloads
python tools/download.py weights --output /data/downloads
python tools/download.py dataset --verify-only --output /data/downloads
python tools/download.py weights --verify-only --output /data/downloads
```

A successful download is renamed from its partial filename only after SHA-256 verification. If downloading in a browser, save the dataset files in `/data/downloads/dataset/` and the model files in `/data/downloads/weights/`. Preserve the `predictions/` subdirectory. For a partial download, use `--verify-only` with `--file` for each selected filename.

Extract verified dataset ZIPs into a common parent such as `/data`. Each has a top-level `ForestSAR/` directory. The following example uses a POSIX shell.

```bash
for part in /data/downloads/dataset/ForestSAR-*.zip; do
    python -m zipfile -e "$part" /data
done
python tools/verify_dataset.py /data/ForestSAR --media --cnr
```

If you have limited disk space, you can check the same annotations, JPEGs, labels and video inventory directly in the verified archives.

```bash
python tools/verify_dataset.py /data/downloads/dataset --archives --media --cnr
```

<!-- begin-files -->

## Dataset

### Annotations

| File | Size | Google Drive |
|:--|--:|:--|
| `ForestSAR-annotations.zip` | 7.38 MB | [Download](https://drive.google.com/file/d/1fIZ3YMSmkdOElwkTaTfC6Mf3Wnj1rHmK/view) |

### Images

| File | Size | Google Drive |
|:--|--:|:--|
| `ForestSAR-images-test.zip` | 734.05 MB | [Download](https://drive.google.com/file/d/1tip_hrxrWEE39I1FE5kQyyjtpDN7H3yc/view) |
| `ForestSAR-images-train-01-of-02.zip` | 3,741.39 MB | [Download](https://drive.google.com/file/d/1jfCJ14kMog-aqBD-4vqEM2ycZwzYXd9j/view) |
| `ForestSAR-images-train-02-of-02.zip` | 1,121.80 MB | [Download](https://drive.google.com/file/d/1WapOo1_L17k8v7UUkeuwGIylJgG0xtZo/view) |
| `ForestSAR-images-val.zip` | 577.21 MB | [Download](https://drive.google.com/file/d/1j8vsc5lfIwfITfKOOEvwNJvRcpIUWC7p/view) |

### Videos

| File | Size | Google Drive |
|:--|--:|:--|
| `ForestSAR-videos-test.zip` | 2,272.17 MB | [Download](https://drive.google.com/file/d/1xgtqdCCVpj-iiCjTlKKTsQutodeOBDLa/view) |
| `ForestSAR-videos-train-01-of-05.zip` | 3,744.83 MB | [Download](https://drive.google.com/file/d/1Y-jq8dZRd3c1rHxb9r-hvQL1smdbGo2y/view) |
| `ForestSAR-videos-train-02-of-05.zip` | 3,686.31 MB | [Download](https://drive.google.com/file/d/1Qxth--aP8IoJo9iZWXbP9ouKVmM4hJD4/view) |
| `ForestSAR-videos-train-03-of-05.zip` | 3,599.57 MB | [Download](https://drive.google.com/file/d/1MgqWyhE3IH2iPurDmT_XkzDg7mqKLQPE/view) |
| `ForestSAR-videos-train-04-of-05.zip` | 3,700.44 MB | [Download](https://drive.google.com/file/d/1KAy3d762qu7fZpA9rSBvCL3U5ScCB0bQ/view) |
| `ForestSAR-videos-train-05-of-05.zip` | 3,502.24 MB | [Download](https://drive.google.com/file/d/1sElBVWGYuQkMdfb0GO0K6MOLiEU-_fJO/view) |
| `ForestSAR-videos-val.zip` | 2,278.27 MB | [Download](https://drive.google.com/file/d/1EaeT2F8MtMn2wKGfh3KO3V3kcVR3oxn3/view) |

### Dataset metadata

| File | Size | Google Drive |
|:--|--:|:--|
| `README.md` | 8,532 B | [Download](https://drive.google.com/file/d/1nkPq_Kvx6tWFnDCxIT2KgdBaep0ZuTBQ/view) |
| `SHA256SUMS` | 1,328 B | [Download](https://drive.google.com/file/d/1apltlUW1K2Z0B344afbYCxTpSw-3xUjn/view) |
| `manifest.json` | 4,392 B | [Download](https://drive.google.com/file/d/1PeFizpYHkqIa-sDfFd-qY2GwnH26zoWj/view) |

## Weights

### Checkpoints

| File | Size | Google Drive |
|:--|--:|:--|
| `osformer_n3.safetensors` | 5.01 MB | [Download](https://drive.google.com/file/d/1MYxOXesESFlYV7XjE0OyT5RvPpnhk0Ql/view) |
| `rtdetrv2_s.safetensors` | 80.64 MB | [Download](https://drive.google.com/file/d/14qwIyNc4offMzmdEv9jc-2BDqKU9O91X/view) |
| `transvod_n3.safetensors` | 581.52 MB | [Download](https://drive.google.com/file/d/1-_aB-spjRU1VGKUZ7BRS0k0UB4NX-nx3/view) |
| `transvod_n5.safetensors` | 581.72 MB | [Download](https://drive.google.com/file/d/1lQWDGVLNRS9tWEdiotqlet8cmTwbRZ2U/view) |
| `yolo26n.safetensors` | 5.11 MB | [Download](https://drive.google.com/file/d/1NO9q-mA4CQxRhRZq-0w-7GQ70Pb3QCv1/view) |
| `yolov8n.safetensors` | 6.08 MB | [Download](https://drive.google.com/file/d/1do9Ljf-NCoD_tc9VaeVI6Nif61gnISCL/view) |
| `yolovpp_n3.safetensors` | 22.77 MB | [Download](https://drive.google.com/file/d/1pRogl0ihezp6qwhPMgTncwbgD1EGDjEv/view) |
| `yolovpp_n5.safetensors` | 22.77 MB | [Download](https://drive.google.com/file/d/10_KDl4V05FQDmZptwY2bLvo2U60QjwBR/view) |
| `yolox_s.safetensors` | 35.89 MB | [Download](https://drive.google.com/file/d/1DebzHAl3VbW8QmEIvlL7qCjrB6wYalX7/view) |

### Predictions

| File | Size | Google Drive |
|:--|--:|:--|
| `predictions/osformer_n3.json.gz` | 837,611 B | [Download](https://drive.google.com/file/d/1LIOw25aCMTfgp3iCw6EGUYAwpB6hDQ6O/view) |
| `predictions/rtdetrv2_s.json.gz` | 8.76 MB | [Download](https://drive.google.com/file/d/1v7XqP6RAaJ4DMFN0CcT208CGQ_7pS6vo/view) |
| `predictions/transvod_n3.json.gz` | 8.95 MB | [Download](https://drive.google.com/file/d/1XlZ5Zqf19BzZACRdAyp2R3kLZKgSCLM_/view) |
| `predictions/transvod_n5.json.gz` | 8.94 MB | [Download](https://drive.google.com/file/d/1C0mKz-U_qvB_dlEBz9TaQbP49YN7XG-U/view) |
| `predictions/yolo26n.json.gz` | 887,485 B | [Download](https://drive.google.com/file/d/1MEtaaAbirX8CGBG6r02FvkitPon9Hi35/view) |
| `predictions/yolov8n.json.gz` | 1.35 MB | [Download](https://drive.google.com/file/d/1KxSTzp-vomCUN2yGHjccbMbmd-Jdqpzr/view) |
| `predictions/yolovpp_n3.json.gz` | 395,544 B | [Download](https://drive.google.com/file/d/1IkozcLucUTKR9ocQVSIFF3W44JjS4u7-/view) |
| `predictions/yolovpp_n5.json.gz` | 805,806 B | [Download](https://drive.google.com/file/d/119G3sRckUYTt87jJgCXmAX7gvTqffa1V/view) |
| `predictions/yolox_s.json.gz` | 2.76 MB | [Download](https://drive.google.com/file/d/1JeV3_s9C2nAl4D5JLRfc5xPYRh7DczZB/view) |

### Model tools and metadata

| File | Size | Google Drive |
|:--|--:|:--|
| `README.md` | 5,178 B | [Download](https://drive.google.com/file/d/1FPvH6YW3dtBZsVFkm2mi_Kha0NsC8IAd/view) |
| `SHA256SUMS` | 2,053 B | [Download](https://drive.google.com/file/d/1kfbGGNxOtBZ9KG4TR1o6wm90_42eGKLP/view) |
| `load_weights.py` | 7,337 B | [Download](https://drive.google.com/file/d/1r83fIu8PlvEqAEJ6f-po3zn087veqEsR/view) |
| `metrics.json` | 20,130 B | [Download](https://drive.google.com/file/d/1W40A_z2BFL8g2IAFyDWHuAnaFvyE3VW9/view) |
| `models.json` | 4,702 B | [Download](https://drive.google.com/file/d/1UweztRgyoFMUin0wKzx2Ew9x8zRpBhLr/view) |
| `replay.py` | 3,330 B | [Download](https://drive.google.com/file/d/1mb3rf0ZUuwzrWMTEM0scbmktNf-fJPZz/view) |

<!-- end-files -->
