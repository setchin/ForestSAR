# Model weights

[Download checkpoints](downloads.md#checkpoints) · [Saved predictions](downloads.md#predictions) · [Loaders and metadata](downloads.md#model-tools-and-metadata) · [Checksums](../release/SHA256SUMS) · [Evaluation](evaluation.md)

The nine validation-selected checkpoints correspond to the detector rows of Table 2. Each file contains tensors for a one-class detector. The architecture, parameter count, required reference frames and input transformations matter when loading a checkpoint.

[Run YOLO26-n or YOLOv8-n on the full test split](evaluation.md#run-a-checkpoint-on-the-test-split) using the public files, or [replay one evaluation](downloads.md#reproduce-one-result) without a GPU.

| Configuration | Input frames | Weights | AP₅₀:₉₅ |
|:--|--:|:--|--:|
| YOLOX-s | 1 | `yolox_s.safetensors` | 5.42 |
| YOLOv8-n | 1 | `yolov8n.safetensors` | 18.74 |
| YOLO26-n | 1 | `yolo26n.safetensors` | 19.02 |
| RT-DETRv2-s | 1 | `rtdetrv2_s.safetensors` | 18.39 |
| OSFormer | 3 | `osformer_n3.safetensors` | 12.14 |
| YOLOV++ | 3 | `yolovpp_n3.safetensors` | 12.13 |
| YOLOV++ | 5 | `yolovpp_n5.safetensors` | 11.60 |
| TransVOD++ | 3 | `transvod_n3.safetensors` | 16.27 |
| TransVOD++ | 5 | `transvod_n5.safetensors` | 16.39 |

## Inspect or load

To download a single checkpoint, run these commands from the repository root. The download helper verifies the SHA-256 checksum of each file. Substitute any filename from the table above for `yolo26n.safetensors`.

```bash
python -m pip install "gdown>=5.2"
python tools/download.py weights --output /data/downloads --file yolo26n.safetensors --file models.json --file load_weights.py --file replay.py --file README.md
```

The bundle includes a model inventory (`models.json`), framework-specific instructions (`README.md`), a strict loader (`load_weights.py`) and a prediction replay utility (`replay.py`). Keep both Python files together because the loader imports shared constants from the replay utility. Use a separate process for each model. The general verification environment in this repository can inspect tensor names without importing any detector code.

```bash
python -m pip install -r requirements.txt
python -c "from safetensors import safe_open; f = safe_open('/data/downloads/weights/yolo26n.safetensors', framework='numpy'); print(len(f.keys()))"
```

To run a sample forward pass, install the dependencies listed in the weight bundle and point `--repos` to the matching model adapters. From the downloaded weights directory, run the following command.

```bash
python load_weights.py --repos /path/to/repos --model yolo26n \
  --images /data/ForestSAR/images/test/FS_0099/frame_000003.jpg
```

YOLO26-n and YOLOv8-n use the installed Ultralytics package (8.4.63). The remaining models use the ForestSAR variants of [YOLOX](https://github.com/Megvii-BaseDetection/YOLOX), [RT-DETR](https://github.com/lyuwenyu/RT-DETR), [OSFormer](https://github.com/q2479036243/OSFormer), [YOLOV](https://github.com/YuHengsss/YOLOV) and [TransVOD++](https://github.com/qianyuzqy/TransVOD_plusplus). The bundle documents upstream revisions. Model-specific adapters from the authors' experiments are separate from the weights. A stock upstream checkout may need changes for the one-class heads and data loaders.

## What was tested

- All nine exports matched their original states in tensor names, shapes, data types and bytes. Each was loaded strictly and compared on a real input group using CPU FP32.
- Predictions for all nine configurations were rescored on the full test set. The ID mapping preserved the overall COCO scores. The saved predictions let you check this without installing the detector frameworks.
- The full-test comparison uses archived detections. The sample forward checks cover one input group per configuration. The original training pool included auxiliary images excluded from the public core. [Read about the split](dataset.md#how-to-read-the-statistics).

## Terms

The [ForestSAR licence](../LICENSE) covers the authors' contributions. Third-party code and pretrained parameters remain subject to their upstream terms, including those of [Ultralytics](https://www.ultralytics.com/license). Check the applicable terms before redistributing a model.
