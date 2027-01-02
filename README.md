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
      tag: 1.6.0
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

- 1.6.0: six more rounds of 3 epochs from 1.5.0 with `lr0=0.001`. Later rounds were averaged with the weights before them (40 % 1.5.0 and 30 % each of rounds three and four, then 60 % round five, then 40 % round six). About 6,900 new cut-outs: 1,870 from walks at night with dogs and cats, 1,740 of cats at doors at night, 1,690 from dusk and dawn, when a camera is already in infrared and 1.5.0 took still things such as a bag, a planter or a heap for a cat or a person, 900 without any animal or person (shadows on snow, boards, a piece of a roof, a gate post, an empty corner of stairs, a bowl, a paddling pool, wheels) and 690 of one small dark dog on a leash, under a lamp, at dusk and on a doormat. Pictures of dogs were repeated more often: among small animals at night there had been up to four times more cats than dogs, so the model guessed cat. The bias of cat is 0.1 below the trained value.
- 1.5.0: 3 more epochs from 1.4.0 with `lr0=0.001`, then averaged with it (60 % new, 40 % old). New pictures: 520 of metal bowls lying upside down on a lawn at dusk and at night, which 1.4.0 took for cats or dogs, 145 of a person bending down at the lower edge of the picture, 60 of an empty lawn under a lamp. The bias of cat is 0.2 below the trained value.
- 1.4.0: sixteen short rounds of 3 to 8 epochs from 1.3.0, with `lr0` going down from 0.003 to 0.001. After most rounds the new weights were averaged with the ones before. Most rounds added pictures of one kind of mistake: 1,900 wide regions with black below the picture (what Frigate sends when a lot moves at once), 1,700 animals only 12 to 36 pixels high, 1,400 people far away and things that look like animals, 3,100 children and prams (partly cut out of COCO with the masks of COCO and LVIS), 600 garden chairs in the sun. At the end the bias of cat was lowered by 0.35, because the model was too eager to use this name.
- 1.3.0: 8 more epochs with `lr0=0.003`, from a 1.2.0 that had never seen the test pictures.
- 1.2.0: 8 more epochs from the `model.pt` of 1.1.0.
- 1.1.0: two rounds, 20 epochs from `yolo26s.pt`, then 15 from `model.pt` with the other seasons and the pasted pictures added.
- Labels: drafted by Grounding DINO, YOLO26x and YOLO11x. Every disputed one was checked by eye, and unclear spots were painted grey. For 1.4.0 the model also searched its own training pictures for objects without a label: about 1,100 cars, 260 dogs, 90 people and 14 cats were added.
- Hard pictures were repeated. The camera pictures are private.
- Since 1.3.0 a new version must pass a fixed set of 526 pictures that no training may use, since 1.4.0 also a set of cut-outs that show the mistakes above, 8,844 by now. That set knows only mistakes that already happened, so since 1.5.0 every new version also searches the latest recordings the way Frigate does, in regions of 320 to 640 pixels, because tests on whole pictures had missed the bowl. Since 1.6.0 it is compared region by region with the version before on about 23,700 saved frames, dusk and dawn included, and plays recordings with known mistakes through a real Frigate.

| Pictures | 1.1.0 | 1.2.0 | 1.3.0 | 1.4.0 | 1.5.0 | 1.6.0 |
| --- | --- | --- | --- | --- | --- | --- |
| Frigate events, empty scenes, moments when Frigate lost an object | about 14,000 | 15,872 | 15,960 | 15,740 | 15,740 | about 15,700 |
| Frames from continuous recordings | | 16,959 | 50,882 | 62,571 | 63,056 | about 69,400 |
| Made by pasting cut-outs on empty scenes | 2,749 | 2,749 | 17,458 | 30,511 | 30,754 | about 30,700 |
| COCO | 6,177 | 6,177 | 6,177 | 9,378 | 9,378 | 9,378 |

## License

A model keeps the license of the model it was exported or trained from, and its release notes name that source.

- 1.1.0 and later are trained from [YOLO26](https://github.com/ultralytics/ultralytics), so this repository is under AGPL-3.0, see [LICENSE](LICENSE).
- 1.0.0 is exported from [YOLOv9](https://github.com/WongKinYiu/yolov9), which is under GPL-3.0.
