# Evaluate detections

[Dataset](dataset.md) · [Weights](weights.md) · [Paper metrics](../benchmarks/paper.csv) · [Rescored predictions](../benchmarks/rescored.csv)

## Score a submission

Prepare a JSON array of detections in COCO result format. Each record contains `image_id`, `category_id` (0 for person), `bbox` in original-image pixel coordinates [left, top, width, height], and `score`. Use image IDs from the released `annotations/test.json`. Do not concatenate predictions from different methods.

```bash
python tools/evaluate.py /data/ForestSAR detections.json
python tools/evaluate.py /data/ForestSAR detections.json --conditions
```

The evaluator accepts either JSON or gzip-compressed JSON. It includes all test images, even if a model emits no detections on some frames. A prediction on an empty target can be a false positive. It preserves each model's scores and uses the standard COCO bounding-box evaluator with at most 100 detections per image. Ground-truth annotation IDs must be positive because the evaluator reserves zero for unmatched detections.

To check the evaluation without running a detector, use the saved predictions from the weight bundle.

```bash
python tools/evaluate.py /data/ForestSAR /data/downloads/weights/predictions/yolo26n.json.gz --compare yolo26n
```

The comparison reads the four detection metrics from Table 2. It exits with a nonzero status if a metric differs at the reported precision. This checks the scorer and the ID mapping. It does not rerun the model.

To reproduce all nine rows, place the nine compressed files under `/data/downloads/weights/predictions/`. This also checks AP by size, visibility and contrast against [the archived results](../benchmarks/rescored.csv). Only the annotation archive and predictions are needed.

```bash
python tools/reproduce.py /data/ForestSAR /data/downloads/weights
```

## Conditions

The three size columns use COCO area ranges. Visibility and local contrast each group **whole clips**. Each group pools the predictions and ground truth from six clips, including all empty targets. Averaging the individual clip AP values would answer a different question.

| Attribute | Low (images / boxes) | Medium | High |
|---|---:|---:|---:|
| Historical visibility | 698 / 643 | 748 / 856 | 826 / 1,875 |
| Local CNR | 790 / 808 | 812 / 1,899 | 670 / 667 |

The fixed assignments are in `annotations/test_groups.json`. For reproducibility, the release preserves the historical computation. It takes the mean of valid test ratings within each clip and the 30th and 70th percentiles across those means. For CNR it computes a median per clip followed by tertiles across clips (approximately 0.603 and 0.840). Use [the dedicated evaluation field](visibility.md#historical-test-ratings) for this analysis.

For local CNR, round the box outwards, expand by one width and height on either side, clip to the image and exclude the centre. Divide the absolute difference of the two grayscale means by the ring's population standard deviation plus 10⁻⁶. Other people may be visible within this ring.

On the public core, **14,947 of 45,008 boxes (33.21%)** have a CNR at or below 0.5. The paper's 32.8% should not be applied as an image-level rate for this release. An image can have multiple boxes with different CNR values, or no box at all. Run `python tools/verify_dataset.py /data/ForestSAR --cnr` to recompute the distribution.

| CNR | ≤ 0.25 | (0.25, 0.5] | (0.5, 0.75] | (0.75, 1] | (1, 1.5] | (1.5, 2] | > 2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Boxes | 6,440 | 8,507 | 9,618 | 7,950 | 7,994 | 2,836 | 1,663 |

## Reading the tables

[Table 2 values](../benchmarks/paper.csv) are transcribed from the camera-ready paper. [Rescored metrics](../benchmarks/rescored.csv) use the saved predictions and positive annotation IDs. S, M and L are box sizes. VL, VM, VH refer to the visibility groups and CL, CM, CH to the CNR groups.

For YOLOX-s the two blocks of condition-specific numbers in Table 3 are interchanged relative to the archived evaluation. Recomputing on the fixed groups gives 2.47 / 3.45 / 7.97 for visibility and 0.22 / 8.24 / 6.93 for CNR, in low-to-high order. The overall metrics are unaffected. The machine-readable rescoring table follows the group assignments.

The human study used 100 target frames. Comparing those results directly against scores pooled over 2,272 frames would confound subject and sample differences. This release evaluates detectors only.

![Ground truth and predictions for two people across three frames.](../assets/detections.png)
