from ultralytics import YOLO
import torch

print("使用设备:", "GPU" if torch.cuda.is_available() else "CPU")

model = YOLO("best.pt")

model.train(
    data="dataset/SCB5_Teacher_Behavior_Stand_BlackBoard_Sreen_20250406.yaml",
    epochs=20,
    imgsz=640,
    batch=2,          # 显存不够就降低 batch
    device=0 if torch.cuda.is_available() else "cpu",  # 指定设备
    workers=0,
    verbose=True,
    project="runs/detect",
    name="train5",
)
