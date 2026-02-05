# train.ps1
# Stable YOLOv8 training for thin-object detection on small datasets (Windows)
# 1. Download the dataset from the link: https://drive.google.com/file/d/1vR3GfQ2jD-rDjO45L9tPcJnSj51OJ5UW/view?usp=sharing
# 2. Unzip the dataset to the current directory
# 3. Run the script 
# .\train.ps1 -MODEL yolov8n.pt


param (
    [string]$MODEL = "yolov8s.pt",
    [int]$IMGSZ = 640,
    [int]$EPOCHS = 150,
    [int]$BATCH = 4
)

Write-Host "Starting YOLO training with model=$MODEL imgsz=$IMGSZ epochs=$EPOCHS batch=$BATCH"

yolo detect train `
  model=$MODEL `
  data=../datasets/bike-safety-rod/data.yaml `
  imgsz=$IMGSZ `
  epochs=$EPOCHS `
  batch=$BATCH `
  optimizer=AdamW `
  lr0=0.0005 `
  cos_lr=True `
  mosaic=0.4 `
  mixup=0.0 `
  workers=2 `
  cache=False `
  patience=50 `
  amp=False
