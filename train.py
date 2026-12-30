import shutil
import sys

from ultralytics import YOLO
from ultralytics.utils import YAML

start, epochs = sys.argv[1], int(sys.argv[2])
model = YOLO(start)
YAML.save("dataset/data.yaml", {"train": "images/train", "val": "images/val", "names": model.names})

model.train(
    data="dataset/data.yaml",
    epochs=epochs,
    imgsz=320,
    batch=128,
    optimizer="SGD",
    lr0=0.004,
    lrf=0.05,
    cos_lr=True,
    warmup_epochs=1,
    mosaic=0.3,
    close_mosaic=(epochs + 3) // 4,
    scale=0.35,
    translate=0.1,
    degrees=4,
    hsv_s=0.5,
    hsv_v=0.35,
)

shutil.copy(model.trainer.last, "model.pt")
YOLO("model.pt").export(format="onnx", imgsz=320, opset=17)
