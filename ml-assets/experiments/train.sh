#!/usr/bin/env bash
# Stable YOLOv8 training for thin-object detection on small datasets
# 1. Download the dataset from the link: https://drive.google.com/file/d/1vR3GfQ2jD-rDjO45L9tPcJnSj51OJ5UW/view?usp=sharing
# 2. Unzip the dataset to the current directory
# 3. Run the script 
# chmod +x train.sh
#./train.sh
#./train.sh yolov8n.pt

MODEL=${1:-yolov8s.pt}
IMGSZ=${2:-640}
EPOCHS=${3:-150}
BATCH=${4:-4}

echo "Starting YOLO training with model=$MODEL imgsz=$IMGSZ epochs=$EPOCHS batch=$BATCH"

yolo detect train \
  model=$MODEL \
  data=../datasets/bike-safety-rod/data.yaml \
  imgsz=$IMGSZ \
  epochs=$EPOCHS \
  batch=$BATCH \
  optimizer=AdamW \
  lr0=0.0005 \
  cos_lr=True \
  mosaic=0.4 \
  mixup=0.0 \
  workers=2 \
  cache=False \
  patience=50 \
  amp=False
