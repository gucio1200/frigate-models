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
      tag: 1.3.0
```

Frigate `config.yml`:

```yaml
model:
  path: /model/model.onnx
  labelmap_path: /model/labels.txt
```

## How the models are trained

[`train.py`](train.py) trains with the settings used since 1.1.0. It reads `dataset/images/{train,val}` and `dataset/labels/{train,val}` in the YOLO format with COCO class numbers, and writes `model.onnx` for Frigate and `model.pt` to start the next round from.

```bash
docker run --rm --gpus all --ipc=host -v "$PWD:/work" -w /work ultralytics/ultralytics:8.4.265 python train.py yolo26s.pt 20
```

- 1.3.0: 8 more epochs with `lr0=0.003`, from a 1.2.0 that had never seen the test pictures.
- 1.2.0: 8 more epochs from the `model.pt` of 1.1.0.
- 1.1.0: two rounds, 20 epochs from `yolo26s.pt`, then 15 from `model.pt` with the other seasons and the pasted pictures added.
- Labels: drafted by Grounding DINO, YOLO26x and YOLO11x. Every disputed one was checked by eye, and unclear spots were painted grey.
- Hard pictures were repeated. The camera pictures are private.
- Since 1.3.0 a new version must pass a fixed set of 526 pictures that no training may use.

| Pictures | 1.1.0 | 1.2.0 | 1.3.0 |
| --- | --- | --- | --- |
| Frigate events, empty scenes, moments when Frigate lost an object | about 14,000 | 15,872 | 15,960 |
| Frames from continuous recordings | | 16,959 | 50,882 |
| Made by pasting cut-outs on empty scenes | 2,749 | 2,749 | 17,458 |
| COCO | 6,177 | 6,177 | 6,177 |

## License

A model keeps the license of the model it was exported or trained from, and its release notes name that source.

- 1.1.0 and later are trained from [YOLO26](https://github.com/ultralytics/ultralytics), so this repository is under AGPL-3.0, see [LICENSE](LICENSE).
- 1.0.0 is exported from [YOLOv9](https://github.com/WongKinYiu/yolov9), which is under GPL-3.0.
