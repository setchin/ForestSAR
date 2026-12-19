# Downloads

[Dataset layout](dataset.md) · [Weights and predictions](weights.md) · [File catalog](../release/files.json) · [SHA-256 checksums](../release/SHA256SUMS)

Use the links in the tables below. An entry marked **Pending upload** has no public Drive link yet. The two bundles can be downloaded independently. Please review the [licence](../LICENSE) before use.

## Which files do I need?

- **Read the labels** — Start with `ForestSAR-annotations.zip`. It includes COCO JSON, 1 fps YOLO labels, a video frame map, test groups and the visibility summary.
- **Score predictions** — The annotations and the corresponding compressed prediction file are sufficient. The score calculation needs neither a GPU nor the videos.
- **View annotated images** — Add the image archive for the split you want. For training, use every part of the training image set.
- **Work at 30 fps** — Download the corresponding video archives. Each individual ZIP contains complete clips. Extract the ZIPs to the same directory. Do not concatenate the ZIPs.
- **Load a detector** — Download the model's `.safetensors` file, `models.json` and the loader. See [model requirements](weights.md).

## Download and check integrity

The helper can list files without contacting Drive. Use Python 3.11 or later. Install `gdown` for online downloads.

```bash
python tools/download.py dataset --list
python -m pip install "gdown>=5.2"
python tools/download.py dataset --output /data/downloads --file ForestSAR-annotations.zip
python tools/download.py dataset --output /data/downloads
python tools/download.py weights --output /data/downloads
python tools/download.py weights --verify-only --output /data/downloads
```

A successful download is renamed from its partial filename only after SHA-256 verification. If downloading in a browser, preserve the filenames, including the `predictions/` directory, and run the same helper with `--verify-only`.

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

| File | Size | Google Drive |
|:--|--:|:--|
| `ForestSAR-annotations.zip` | 7.38 MB | Pending upload |
| `ForestSAR-images-test.zip` | 734.05 MB | Pending upload |
| `ForestSAR-images-train-01-of-02.zip` | 3,741.39 MB | Pending upload |
| `ForestSAR-images-train-02-of-02.zip` | 1,121.80 MB | Pending upload |
| `ForestSAR-images-val.zip` | 577.21 MB | Pending upload |
| `ForestSAR-videos-test.zip` | 2,272.17 MB | Pending upload |
| `ForestSAR-videos-train-01-of-05.zip` | 3,744.83 MB | Pending upload |
| `ForestSAR-videos-train-02-of-05.zip` | 3,686.31 MB | Pending upload |
| `ForestSAR-videos-train-03-of-05.zip` | 3,599.57 MB | Pending upload |
| `ForestSAR-videos-train-04-of-05.zip` | 3,700.44 MB | Pending upload |
| `ForestSAR-videos-train-05-of-05.zip` | 3,502.24 MB | Pending upload |
| `ForestSAR-videos-val.zip` | 2,278.27 MB | Pending upload |
| `README.md` | 8,532 B | Pending upload |
| `SHA256SUMS` | 1,328 B | Pending upload |
| `manifest.json` | 4,392 B | Pending upload |

## Weights

| File | Size | Google Drive |
|:--|--:|:--|
| `README.md` | 5,178 B | Pending upload |
| `SHA256SUMS` | 2,053 B | Pending upload |
| `load_weights.py` | 7,337 B | Pending upload |
| `metrics.json` | 20,130 B | Pending upload |
| `models.json` | 4,702 B | Pending upload |
| `osformer_n3.safetensors` | 5.01 MB | Pending upload |
| `predictions/osformer_n3.json.gz` | 837,611 B | Pending upload |
| `predictions/rtdetrv2_s.json.gz` | 8.76 MB | Pending upload |
| `predictions/transvod_n3.json.gz` | 8.95 MB | Pending upload |
| `predictions/transvod_n5.json.gz` | 8.94 MB | Pending upload |
| `predictions/yolo26n.json.gz` | 887,485 B | Pending upload |
| `predictions/yolov8n.json.gz` | 1.35 MB | Pending upload |
| `predictions/yolovpp_n3.json.gz` | 395,544 B | Pending upload |
| `predictions/yolovpp_n5.json.gz` | 805,806 B | Pending upload |
| `predictions/yolox_s.json.gz` | 2.76 MB | Pending upload |
| `replay.py` | 3,330 B | Pending upload |
| `rtdetrv2_s.safetensors` | 80.64 MB | Pending upload |
| `transvod_n3.safetensors` | 581.52 MB | Pending upload |
| `transvod_n5.safetensors` | 581.72 MB | Pending upload |
| `yolo26n.safetensors` | 5.11 MB | Pending upload |
| `yolov8n.safetensors` | 6.08 MB | Pending upload |
| `yolovpp_n3.safetensors` | 22.77 MB | Pending upload |
| `yolovpp_n5.safetensors` | 22.77 MB | Pending upload |
| `yolox_s.safetensors` | 35.89 MB | Pending upload |

<!-- end-files -->
