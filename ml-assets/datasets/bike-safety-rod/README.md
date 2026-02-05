## Bike Safety Rod Detection (YOLOv8)

This project focuses on detecting thin vertical safety rods on bikes using YOLOv8.
The main challenge is extreme class imbalance, small dataset size (44 train images),
and thin-object geometry.

### Key Challenges

- Thin, high-aspect-ratio objects
- Very small dataset
- Windows GPU memory constraints
- Numerical instability with mixed precision

### Solutions

- Disabled AMP for numerical stability
- Reduced input resolution to 640
- Conservative AdamW learning rate
- Reduced augmentation strength
- Windows-safe dataloader configuration

### Results

- Stable convergence
- Early high recall
- Clean localization on thin objects

### YOLOv8s vs YOLOv8n: final comparison (this is the money slide)

####Final validation results

| Model | Params | GFLOPs | Precision | Recall | mAP@50 | mAP@50–95 | Inference |
|-------|--------|--------|-----------|--------|--------|-----------|-----------|
| YOLOv8s | 11.1M | 28.4 | 0.905 | 0.685 | 0.753 | 0.451 | ~76 ms |
| YOLOv8n | 3.0M | 8.1 | 0.754 | 0.714 | 0.720 | 0.426 | 18 ms |

#### Interpretation (important nuance)

##### YOLOv8s

- Higher precision and mAP
- Better localization quality
- Over-parameterized but still effective

##### YOLOv8n

- Better recall
- Much faster inference (4x)
- Better bias-variance tradeoff for tiny datasets

There is no loser here. This is a trade-off decision.

### Reproducibility

Use `train.ps1` (Windows) or `train.sh` (Linux/WSL).
