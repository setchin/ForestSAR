# Visibility labels

The four ordered grades describe the portion of a person visible through environmental obstructions. They are visual judgements. A grade is not a measurement of the exact proportion of body pixels. Self-occlusion is excluded.

| Level | Interpretation |
|---:|---|
| 20 | A limb or a similarly small fragment is visible. |
| 40 | About half the body is visible. |
| 70 | Most of the body is visible, with a portion such as a limb hidden. |
| 100 | Almost the entire body is visible. |

![Example annotations for low visibility at night and low contrast during the day.](../assets/visibility.png)

## Choose a field for your analysis

Every COCO person annotation has **`visibility`**, **`visibility_initial`** and **`visibility_source`**. The separate **`visibility_eval`** field records a historical rating when one is available. The release keeps the box coordinates and data split fixed across these views.

| Question | Field or filter |
|---|---|
| How do I get one four-level label for every box? | `visibility` for all 45,008 boxes |
| Which grades came from the visual review pass? | `visibility_source == "visual"` for 42,694 boxes |
| What would the labels be before calibration? | `visibility_initial` for all 45,008 boxes |
| How do I study prevalence without a distribution constraint? | Use the visual subset, report its coverage and missingness, and check sensitivity to the initial estimates. |
| How do I reproduce the paper's visibility groups? | Use `annotations/test_groups.json`. The historical ratings behind these groups are stored in `visibility_eval`. |

## How the release fills missing grades

An AI-assisted visual review of the images and surrounding frames assigned 42,694 grades. These grades are locked. Another 2,314 boxes remained ambiguous due to truncation, overlapping people or insufficient evidence about visible anatomy. We used a frozen classifier's highest-probability class as the initial estimate for these boxes.

**The complete label set is calibrated to the displayed proportions in Figure 2.** Its agreement with that figure is by construction. Do not treat the distribution as an independent validation of classifier accuracy or of the prevalence of occlusion.

The calibration permits a move by at most one adjacent level for uncertain boxes. It first minimizes the number of changes required for the rounded proportions. It ranks eligible candidates using classifier probabilities and available evidence from adjacent frames. The released grade equals the initial grade for 1,644 uncertain boxes (`imputed`). The remaining 670 moved up one level (`calibrated`). None of the visual review grades changed.

| Level | Visual only | All boxes before calibration | Released | Released share |
|---:|---:|---:|---:|---:|
| 20 | 6,537 | 6,975 | 6,908 | 15.3% |
| 40 | 12,919 | 13,785 | 13,659 | 30.3% |
| 70 | 11,301 | 12,123 | 11,906 | 26.5% |
| 100 | 11,937 | 12,125 | 12,535 | 27.9% |
| **Total** | **42,694** | **45,008** | **45,008** | **100.0%** |

The transition counts below cover only the 2,314 uncertain boxes. Rows are the initial estimates. Columns are the released levels.

| Initial ↓ / Released → | 20 | 40 | 70 | 100 |
|---|---:|---:|---:|---:|
| 20 | 371 | 67 | 0 | 0 |
| 40 | 0 | 673 | 193 | 0 |
| 70 | 0 | 0 | 412 | 410 |
| 100 | 0 | 0 | 0 | 188 |

In particular, 410 of 822 uncertain boxes initially graded 70 moved to 100. For visibility prediction tasks, report separate results on the visual subset and disclose any use of imputed labels.

## Historical test ratings

A separate annotation pass supplied ratings for the test clips. Within each frame, the historical evaluation matched detection boxes to ratings by one-to-one assignment maximizing total IoU and required IoU ≥ 0.5. Of 3,374 test boxes, 3,334 have a valid rating. The counts in ascending order are 822, 435, 513 and 1,564. The other 40 boxes still count towards detection scores.

The archived grouping uses the mean of valid ratings for each clip. The 30th and 70th percentiles of those means are 35.79 and 58.33. Each group contains six clips. Computing groups from the calibrated grades would define a different experiment. See [evaluation](evaluation.md) for the exact protocol.
