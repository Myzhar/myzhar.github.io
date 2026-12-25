---
title: "OpenCV 5.1: CUDA Comes to the New DNN Engine"
last_modified_at: 2026-12-26 18:00:00 +01:00
description: "OpenCV 5.1 brings CUDA inference to the new DNN engine, passes 85.8% of the ONNX backend tests, adds a 3D visualizer and removes the classic engine."
excerpt: "OpenCV 5.1 is out: GPU inference in the new DNN engine, better ONNX coverage, NumPy-style broadcasting, a 3D visualizer and faster CPU kernels."
date: 2026-12-26 18:00:00 +01:00
author: "Walter Lucetti"
layout: single
classes: single
toc: true
breadcrumbs: false

sitemap: true
noindex: false

header:
  teaser: /assets/images/opencv5/opencv51-teaser.jpg
  og_image: /assets/images/opencv5/opencv51-teaser.jpg
  og_image_alt: "OpenCV logo next to the title OpenCV 5.1 and the highlights: CUDA DNN backend, 85.8% ONNX tests passed, 3D visualizer, FP8 and N-D arrays"
  overlay_image: /assets/images/opencv5/opencv51-teaser.jpg
  overlay_filter: "0.5"
  actions:
    - label: "Release notes"
      url: "https://github.com/opencv/opencv/wiki/OpenCV-Change-Logs"
      target: _blank
    - label: "Install OpenCV 5 Tutorial"
      url: "/tutorials/opencv/installing-opencv5-cuda-ubuntu/"

categories:
  - "News"
tags:
  - "OpenCV"
  - "Deep Learning"
  - "CUDA"
  - "Releases"
---

Five months after [OpenCV 5.0](/posts/opencv5-released/), the first feature update of the 5.x series is here: [OpenCV 5.1.0](https://github.com/opencv/opencv/releases/tag/5.1.0){:target="_blank"} was released on November 6, 2026. I finally had the time to go through the [change log](https://github.com/opencv/opencv/wiki/OpenCV-Change-Logs){:target="_blank"}, and for anyone running neural networks on NVIDIA GPUs, this is the release we were waiting for.

## CUDA inference in the new DNN engine

OpenCV 5.0 introduced a brand-new DNN engine, but GPU inference still needed the old classic engine. With 5.1, the new engine gets its own **CUDA backend**, and the classic engine is gone. According to the release notes, as reported by [Nitero](https://nitero.com/news/opencv-5-1-adds-cuda-inference-and-expands-its-array-tools){:target="_blank"}, the CUDA backend:

- runs networks on GPU-resident `UMat` buffers, using the new `cv::cuda::getCudaAllocator()`;
- supports transformer layers, not only classic CNNs;
- can replay a whole network as a **CUDA Graph**, with one launch per forward pass instead of hundreds of kernel launches;
- can compile kernels at runtime with the cuDNN graph API, when OpenCV is built with the new `WITH_CUDNNJIT` option.

The Python code is the same as before, with the new engine name:

```python
import cv2

net = cv2.dnn.readNetFromONNX("model.onnx", cv2.dnn.ENGINE_OPENCV)
net.setPreferableBackend(cv2.dnn.DNN_BACKEND_CUDA)
net.setPreferableTarget(cv2.dnn.DNN_TARGET_CUDA)
net.enableTF32(True)  # optional, call it before the first forward pass
```

Two warnings from the [LearnOpenCV deep dive](https://learnopencv.com/opencv-5-1-dnn-cuda/){:target="_blank"}: if a single layer of the graph has no CUDA implementation, OpenCV runs **the whole graph on the CPU**, so check the log with `OPENCV_LOG_LEVEL=INFO`; and the `opencv-python` packages on PyPI are CPU-only, so you must build OpenCV from source to use CUDA.

LearnOpenCV also measured the speed on a GTX 1080 Ti, a nine-year-old GPU: OpenCV CUDA is more than 10 times faster than the CPU, and on par with ONNX Runtime:

{% include figure popup=true image_path="/assets/images/opencv5/opencv51-cuda.png" alt="Bar chart of warm forward time at batch 1 on a GTX 1080 Ti. ViT-B/16: OpenCV CPU 128.04 ms, OpenCV CUDA 9.72 ms, ONNX Runtime CUDA 9.49 ms. ResNet-18: OpenCV CPU 16.5 ms, OpenCV CUDA 1.55 ms, ONNX Runtime CUDA 1.68 ms" caption="Data: [LearnOpenCV](https://learnopencv.com/opencv-5-1-dnn-cuda/). Chart: myzhar.tech" %}

On a recent RTX PRO 6000 Blackwell, OpenCV reports ResNet-50 at 0.80 ms with cuDNN JIT, against 0.88 ms for the ONNX Runtime CUDA provider.

## Better ONNX coverage

The [OpenCV team](https://opencv.org/opencv-5-1-onnx-support/){:target="_blank"} measured the new engine against the official ONNX backend test suite: OpenCV 5.1 passes 1,745 of 2,033 tests (85.83%), up from 64.54% for OpenCV 5.0, and slightly more than ONNX Runtime 1.32. They are honest about it: part of the jump comes from an update of the test adapter between the two runs, and passing a test doesn't mean every model runs.

{% include figure popup=true image_path="/assets/images/opencv5/opencv51-onnx.png" alt="Bar chart of ONNX backend tests passed: OpenCV 5.0 64.54%, OpenCV 5.1 85.83%, ONNX Runtime 1.32 83.87%" caption="Data: [opencv.org](https://opencv.org/opencv-5-1-onnx-support/). Chart: myzhar.tech" %}

Among the new operators: FP8, FP4 and INT4 casts, 16-bit quantization, attention layers with key/value caches, and `ImageDecoder`, which decodes JPEG images inside the ONNX graph. For language models, the new `Net::reserveKVCache()` preallocates the attention cache.

## The rest of the release

- **Core**: NumPy-style broadcasting, fused element-wise expressions with `cv::texpr`, many new N-D array operations (`concat`, `split`, `slice`, `squeeze`, `reshape` and more), FP8 matrix types, and `cv::linearAssignment()`, a solver for problems like matching tracks to detections.
- **3D**: a new OpenGL visualizer, `cv::viz3d`, for meshes, point clouds, RGB-D frames and camera trajectories; 3D Gaussian Splatting loading; point-cloud processing; and `cv::slam::VisualOdometry`.
- **Image processing**: text rendering moves to HarfBuzz, with proper support for complex scripts, plus alpha compositing and Oklab color conversions.
- **Video**: a new camera enumeration API and tool, also for Aravis industrial cameras, encoder controls for FFmpeg and GStreamer, and FFmpeg 9.0 support.
- **Calibration**: hand-eye calibration is now available in Python.
- **Performance**: new AVX-512, AVX-VNNI and RISC-V vector kernels, plus ArmPL and KleidiCV backends for Arm, Windows on Arm included.

## What breaks

If you used the classic DNN engine (`ENGINE_CLASSIC`) or the TensorFlow importer, they are removed: convert your models to ONNX and use `ENGINE_OPENCV` or `ENGINE_AUTO`. The comma initializer of `Mat_` and `Matx` is also gone. Most of the remaining 5.0 code compiles without changes.

My [OpenCV 5 installation tutorial](/tutorials/opencv/installing-opencv5-cuda-ubuntu/) was tested with 5.0.0, where GPU inference uses the classic engine. I'll update it, and the [YOLO with CUDA tutorial](/tutorials/opencv/yolo-object-detection-cuda/), after testing 5.1.
