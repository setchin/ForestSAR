# Dataset guide

[Downloads](downloads.md) · [Visibility and provenance](visibility.md) · [Evaluation](evaluation.md)

ForestSAR covers staged wilderness searches in Hong Kong and Kazakhstan. A DJI Matrice 4T captured thermal video from 17 to 110 m above ground. Volunteers stood, sat, lay down, walked or waved under different types of tree cover. A person can disappear behind a branch and become visible again when the viewpoint changes.

<p align="center"><img src="../assets/temporal.png" width="670" alt="The UAV views a person through different canopy gaps in three successive frames."></p>

## Files and time alignment

```text
ForestSAR/
├── annotations/
│   ├── train.json
│   ├── val.json
│   ├── test.json
│   ├── frame_map.csv
│   ├── test_groups.json
│   └── visibility_summary.json
├── videos/{train,val,test}/FS_NNNN.mp4
├── images/{train,val,test}/FS_NNNN/frame_NNNNNN.jpg
└── labels/{train,val,test}/FS_NNNN/frame_NNNNNN.txt
```

Clip identifiers are opaque. Use the split and clip in the annotation files to join the media. Never infer the order of flights from the identifiers.

| COCO field | Meaning |
|---|---|
| `videos[].name` | Public clip ID. A video is a 30 fps thermal MP4. |
| `images[].file_name` | JPEG path relative to `images/<split>/`. |
| `images[].video_id` | Foreign key to `videos[].id`. |
| `images[].frame_id` | Zero-based position in the 1 fps image sequence. The filename starts at one. |
| `images[].video_frame_index` | Zero-based frame index in the released video. |
| `images[].timestamp_sec` | Seconds from the start of this clip. |
| `annotations[].image_id` | ID of the scored 1 fps frame. |
| `annotations[].bbox` | Left, top, width and height in pixels at 1280 × 1024. |
| `annotations[].category_id` | The sole class is `person` with ID 0. Annotation IDs are positive. |
| `annotations[].visibility` | One of 20, 40, 70 and 100. [Provenance and historical evaluation fields](visibility.md) accompany it. |

Use `frame_map.csv` to find the exact position of an annotated JPEG in a video. The targets are sampled once per second. Only those sampled frames carry ground truth. A dense frame absent from the map has no annotation, so it must not be counted as an empty target. JPEG compression can introduce small differences from a raw video decode. Use the released JPEGs for benchmark scoring.

Boxes enclose the visible parts of the person. They do not extrapolate body parts behind vegetation. The YOLO export stores one line per person in normalized `class x_center y_center width height` format. A sampled frame with no person has an empty label file. Use the COCO files to access visibility.

## How to read the statistics

| Scope | Clips | Frames | Boxes | Small | Medium | Large |
|---|---:|---:|---:|---:|---:|---:|
| Training | 144 | 18,231 | 35,106 | 7,370 | 27,432 | 304 |
| Validation | 18 | 2,278 | 6,528 | 2,993 | 3,483 | 52 |
| Test | 18 | 2,272 | 3,374 | 1,474 | 1,815 | 85 |
| **Core** | **180** | **22,781** | **45,008** | **11,837** | **32,730** | **441** |

The size cutoffs use the original box area, with small below 32² pixels and large at or above 96². The test proportions are 43.7%, 53.8% and 2.5%, as shown in Figure 2. The corresponding proportions across the full core are 26.3%, 72.7% and 1.0%.

The original training pool also included 1,171 auxiliary images with 1,058 annotations. These training-only files are excluded from this release. Use the released weights and fixed test set to compare evaluation results. Training on the core alone changes the training pool.

Splits are defined by clip. Separate segments of a recording and similar sites can occur across partitions. The benchmark therefore measures held-out clip performance. It cannot establish performance at unseen sites.

## Privacy and intended use

Public clip and frame names do not encode a date, flight identifier or precise location. Times are relative to each clip. The release excludes the mapping back to the camera files, audio, telemetry and auxiliary streams. The image content may still contain recognizable landscape features. Please respect the participants' privacy and do not attempt to identify volunteers or reconstruct capture locations.

The imagery shows volunteers in staged trials. Results on this benchmark alone do not establish operational readiness for a real search.
