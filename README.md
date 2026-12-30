# frigate-models

Object detection models for [Frigate](https://frigate.video). Every release becomes an image with two files, `/model.onnx` and `/labels.txt`, which Frigate mounts as a read-only volume.

## Use it

Volume in the app-template chart:

```yaml
persistence:
  model:
    type: image
    image:
      repository: ghcr.io/gucio1200/frigate-models
      tag: 1.1.0
```

Frigate `config.yml`:

```yaml
model:
  path: /model/model.onnx
  labelmap_path: /model/labels.txt
```

## How 1.1.0 was trained

[`train.py`](train.py) trains with the settings used for 1.1.0. It reads `dataset/images/{train,val}` and `dataset/labels/{train,val}` in the YOLO format with COCO class numbers, and writes `model.onnx` for Frigate and `model.pt` to start the next round from.

```bash
docker run --rm --gpus all --ipc=host -v "$PWD:/work" -w /work ultralytics/ultralytics:8.4.265 python train.py yolo26s.pt 20
```

- Pictures: about 14,000 crops of Frigate events, empty scenes and moments when Frigate lost an object, plus 6,177 from COCO. The camera pictures are private.
- Labels: drafted by Grounding DINO, YOLO26x and YOLO11x. Every disputed one was checked by eye, and unclear spots were painted grey.
- Another 2,749 pictures were made by pasting on empty summer and autumn scenes, because the older recordings had almost no people or animals: 2,189 got people, dogs or cats, and 560 only shapes filled with background, so that the model does not learn the pasting itself.
- Two rounds: 20 epochs from `yolo26s.pt`, then 15 from `model.pt` with the other seasons and the pasted pictures added. Hard pictures were repeated.

## License

A model keeps the license of the model it was exported or trained from, and its release notes name that source.

- 1.1.0 is trained from [YOLO26](https://github.com/ultralytics/ultralytics), so this repository is under AGPL-3.0, see [LICENSE](LICENSE).
- 1.0.0 is exported from [YOLOv9](https://github.com/WongKinYiu/yolov9), which is under GPL-3.0.
