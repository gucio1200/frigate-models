# frigate-models

Object detection models for [Frigate](https://frigate.video). Every release becomes an image with two files, `/model.onnx` and `/labels.txt`, which Frigate mounts as a read-only volume.

## Publish a model

Create a release with both files. The tag is the version, and the workflow pushes the image under the same tag:

```sh
gh release create 1.1.0 model.onnx labels.txt --repo gucio1200/frigate-models --title 1.1.0 --notes "What changed"
```

- New weights with the same input size and labels: raise the middle number.
- Another input size, model type or label list: raise the first number, because Frigate's `config.yml` has to change too.
- The last number is always 0. Renovate may merge patch updates without asking, and a new model should wait for a review.

## Use it

Volume in the app-template chart:

```yaml
persistence:
  model:
    type: image
    image:
      repository: ghcr.io/gucio1200/frigate-models
      tag: 1.0.0
```

Frigate `config.yml`:

```yaml
model:
  path: /model/model.onnx
  labelmap_path: /model/labels.txt
```

## License

A model keeps the license of the model it was exported or trained from, and its release notes name that source.

- 1.1.0 is trained from [YOLO26](https://github.com/ultralytics/ultralytics), so this repository is under AGPL-3.0, see [LICENSE](LICENSE).
- 1.0.0 is exported from [YOLOv9](https://github.com/WongKinYiu/yolov9), which is under GPL-3.0.
