<div align="center">

# ForestSAR

### A Video-Native UAV Thermal Benchmark for Missing Person Detection under Canopy Occlusion

**AAAI 2027**

[Jialiang Wang](https://openreview.net/profile?id=~Jialiang_Wang5)<sup>1</sup>\* · [Pei Wang](https://openreview.net/profile?id=~PEI_WANG22)<sup>1,2</sup>\* · [Maonan Wang](https://openreview.net/profile?id=~Maonan_Wang1)<sup>1</sup>† · [Yuhan Li](https://openreview.net/profile?id=~Yuhan_Li21)<sup>1</sup> · [Xi Chen](https://openreview.net/profile?id=~XI_CHEN114)<sup>1,2</sup> · [Ben M. Chen](https://openreview.net/profile?id=~Ben_M._Chen1)<sup>1,2</sup>

<sup>1</sup> The Chinese University of Hong Kong &nbsp; · &nbsp; <sup>2</sup> Hong Kong Centre for Logistics Robotics<br>
\* Equal contribution &nbsp; · &nbsp; † Corresponding author

[**Paper record**](https://www.mae.cuhk.edu.hk/~bmchen/conference.html) &nbsp; · &nbsp; [**Download dataset**](docs/downloads.md#dataset) &nbsp; · &nbsp; [**Model weights**](docs/weights.md) &nbsp; · &nbsp; [**Evaluation**](docs/evaluation.md) &nbsp; · &nbsp; [**Citation**](#citation)

</div>

![Two sequences of three thermal images. Green and red boxes show how the visible parts of a person change from frame to frame.](assets/visibility.png)

*One second separates adjacent images. In the top row a person becomes visible through gaps in the canopy. In the bottom row much of the body is visible, yet the target blends into the trail.*

## What can a detector learn from the next frame?

ForestSAR is a thermal video benchmark for locating people beneath tree cover. As a UAV moves, a gap between branches may briefly reveal an arm or a torso. The task is to draw a box around the visible parts of each person on a **target frame**. A video detector may also examine other frames from the same clip. Both settings are scored on the same targets.

The flights took place in Hong Kong and Kazakhstan with volunteers in staged search scenarios. The benchmark includes moving and stationary people, day and night flights, and three forest types.

| Split | Clips | 1 fps images | Person boxes | Images without boxes |
|:--|--:|--:|--:|--:|
| Train | 144 | 18,231 | 35,106 | 4,030 |
| Validation | 18 | 2,278 | 6,528 | 726 |
| Test | 18 | 2,272 | 3,374 | 780 |
| **Total** | **180** | **22,781** | **45,008** | **5,536** |

## Download ForestSAR

| Google Drive files | Size | Contents |
|:--|--:|:--|
| [Annotations](docs/downloads.md#annotations) | 7.38 MB | COCO boxes with visibility levels, YOLO labels, frame map and test groups |
| [Thermal images](docs/downloads.md#images) | 6.17 GB | 22,781 JPEGs sampled at 1 fps across all three splits |
| [Thermal videos](docs/downloads.md#videos) | 22.78 GB | 180 clips at 30 fps in seven independently extractable archives |
| [Checkpoints](docs/downloads.md#checkpoints) and [predictions](docs/downloads.md#predictions) | 1.38 GB | Nine trained models, saved detections, metrics and loading tools |

To try the benchmark, [reproduce the YOLO26-n result](docs/downloads.md#reproduce-one-result) with an 8.26 MB download. For the complete release, see the [download instructions](docs/downloads.md) and [SHA-256 checksums](release/SHA256SUMS).

- [Dataset guide](docs/dataset.md) · 30 fps thermal videos, 1280 × 1024 images, COCO annotations, YOLO labels and frame alignment.
- [Visibility labels](docs/visibility.md) · Four levels, label provenance, imputation and the separate ratings used for the paper’s test groups.
- [Model zoo](docs/weights.md) · Nine detector configurations and instructions for loading weights.

## Explore the dataset

Use Python 3.11 in a fresh environment. Extract the [data archives](docs/downloads.md) into the same parent directory so that the three splits share one `ForestSAR/` data root. Keep the data outside your Git checkout.

```bash
python -m pip install -r requirements.txt
python tools/verify_dataset.py /data/ForestSAR
python tools/visualize.py /data/ForestSAR --split test --frames 3 --out preview.png
```

The preview shows consecutive annotated frames, elapsed time within the clip and a visibility level for each box. An asterisk marks a model-assisted estimate. For the complete image and label check, add `--media --cnr` to the verification command.

<details>
<summary><strong>See the capture setup and dataset statistics</strong></summary>

![ForestSAR data collection and distributions of visibility, contrast, target size, weather and forest type, reproduced from Figure 2.](assets/overview.png)

Figure 2 from the paper. The [release notes](docs/dataset.md#how-to-read-the-statistics) specify which population each statistic describes.

</details>

## Detection results

Table 2 of the paper reports COCO bounding-box metrics in percent. The test set includes all 2,272 target frames, including the 780 frames with no annotated person. The number of inputs includes the target frame.

| Detector | Frames | AP₅₀ | AP₇₅ | AP₅₀:₉₅ | AR₁₀₀ |
|:--|--:|--:|--:|--:|--:|
| YOLOX-s | 1 | 14.57 | 2.77 | 5.42 | 24.08 |
| YOLOv8-n | 1 | 44.50 | 10.95 | 18.74 | 30.01 |
| YOLO26-n | 1 | **45.23** | 11.20 | **19.02** | 29.67 |
| RT-DETRv2-s | 1 | 44.07 | **11.82** | 18.39 | **34.32** |
| OSFormer | 3 | 32.97 | 5.24 | 12.14 | 22.21 |
| YOLOV++ | 3 | 31.49 | 6.36 | 12.13 | 20.22 |
| YOLOV++ | 5 | 29.67 | 5.77 | 11.60 | 19.51 |
| TransVOD++ | 3 | **38.72** | 10.02 | 16.27 | **28.41** |
| TransVOD++ | 5 | 38.32 | **10.81** | **16.39** | 28.39 |

Bold marks the best result within the single-frame or video group. [Download the table as CSV](benchmarks/paper.csv), [run YOLO26-n or YOLOv8-n on the test split](docs/evaluation.md#run-a-checkpoint-on-the-test-split) or [evaluate your own detections](docs/evaluation.md).

![Three consecutive frames comparing the ground truth with four detectors on a forest trail.](assets/detections.png)

*The two hikers are near the upper edge. Each row shows a different target frame. The first column gives the annotations.*

## Citation

```bibtex
@inproceedings{wang2027forestsar,
  title     = {{ForestSAR}: A Video-Native {UAV} Thermal Benchmark for Missing Person Detection under Canopy Occlusion},
  author    = {Wang, Jialiang and Wang, Pei and Wang, Maonan and Li, Yuhan and Chen, Xi and Chen, Ben M.},
  booktitle = {Proceedings of the AAAI Conference on Artificial Intelligence},
  year      = {2027},
  url       = {https://github.com/setchin/ForestSAR}
}
```

## Use and contact

The ForestSAR release is provided under [CC BY-NC 4.0](LICENSE). Third-party materials retain their own terms. Please respect the volunteers’ privacy. For technical questions, [open an issue](https://github.com/setchin/ForestSAR/issues). Report privacy concerns privately to [Maonan Wang](mailto:maonanwang@cuhk.edu.hk).

This research was supported by InnoHK through the Hong Kong Centre for Logistics Robotics and the Research Grants Council of Hong Kong SAR under grants 14217922, 14209623, 14209424 and 14200524.
