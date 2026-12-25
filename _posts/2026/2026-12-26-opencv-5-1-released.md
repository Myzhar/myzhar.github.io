---
title: "OpenCV 5.1: CUDA Comes to the New DNN Engine"
last_modified_at: 2026-12-26 18:00:00 +01:00
description: "OpenCV 5.1 brings CUDA inference to the new DNN engine, passes 85.8% of the ONNX backend tests, adds a 3D visualizer and removes the classic engine."
excerpt: "OpenCV 5.1 is out: GPU inference in the new DNN engine, better ONNX support, NumPy-style broadcasting, a 3D visualizer and new CPU kernels."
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
      url: "https://github.com/opencv/opencv/wiki/OpenCV-5.1"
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

Five months after [OpenCV 5.0](/posts/opencv5-released/), the first feature update of the 5.x series is here: [OpenCV 5.1.0](https://github.com/opencv/opencv/releases/tag/5.1.0){:target="_blank"} was released on November 6, 2026. I finally had the time to go through the [change log](https://github.com/opencv/opencv/wiki/OpenCV-Change-Logs#version510){:target="_blank"}, and for anyone running neural networks on NVIDIA® GPUs, this is the release we have been waiting for.

## CUDA inference in the new DNN engine

OpenCV 5.0 introduced a brand-new DNN engine, but it was CPU-only: OpenCV's own CUDA inference still needed the old classic engine. With 5.1, the new engine gets its own **CUDA backend**, and the classic engine is gone. According to the [official release summary](https://github.com/opencv/opencv/wiki/OpenCV-5.1#updated-dnn-module){:target="_blank"}, the CUDA backend:

- runs networks on GPU-resident `UMat` buffers, using the new `cv::cuda::getCudaAllocator()`;
- supports transformer layers, not only classic CNNs;
- can replay a whole network as a **CUDA Graph**, when the input shapes are fixed, with one launch per forward pass instead of one per kernel;
- can compile kernels at runtime with the cuDNN graph API, when OpenCV is built with the new `WITH_CUDNNJIT` option instead of `WITH_CUDNN`.

The Python code is almost the same as before: `ENGINE_OPENCV` replaces `ENGINE_CLASSIC`, and you can also leave it out, because it is now the default:

```python
import cv2

net = cv2.dnn.readNetFromONNX("model.onnx", cv2.dnn.ENGINE_OPENCV)
net.setPreferableBackend(cv2.dnn.DNN_BACKEND_CUDA)
net.setPreferableTarget(cv2.dnn.DNN_TARGET_CUDA)
```

On Ampere and newer GPUs, the backend uses TF32 math by default, which is faster but less precise. Call `net.enableTF32(False)` if you need exact FP32 results.

Two warnings before you try it:

- **One unsupported layer is enough to lose the GPU.** If a single layer has no CUDA implementation, or the graph contains control flow like `If` or `Loop`, OpenCV runs the whole graph on the CPU. Set `OPENCV_LOG_LEVEL=INFO` and check the log. In 5.1.0 this happens with common models too: [YOLO11 and YOLO26 are reported to fall back to the CPU](https://github.com/ZoneMinder/pyzmNg/issues/119){:target="_blank"}, because the new engine has no CUDA version of the `Resize` layer.
- **The `opencv-python` packages on PyPI are CPU-only.** To use CUDA, you must build OpenCV from source, together with the `opencv_contrib` modules.

[LearnOpenCV](https://learnopencv.com/opencv-5-1-dnn-cuda/){:target="_blank"} measured the speed on a GTX 1080 Ti, a nine-year-old GPU, paired with a Core i7-6850K. With a batch of 1, the forward pass on CUDA is more than 10 times faster than on the CPU, and on par with ONNX Runtime:

{% include figure popup=true image_path="/assets/images/opencv5/opencv51-cuda.png" alt="Bar chart of warm forward time at batch 1 on a GTX 1080 Ti. ViT-B/16: OpenCV CPU 128.04 ms, OpenCV CUDA 9.72 ms, ONNX Runtime CUDA 9.49 ms. ResNet-18: OpenCV CPU 16.5 ms, OpenCV CUDA 1.55 ms, ONNX Runtime CUDA 1.68 ms" caption="Data: [LearnOpenCV](https://learnopencv.com/opencv-5-1-dnn-cuda/). Chart: myzhar.tech" %}

On a recent RTX PRO 6000 Blackwell, the OpenCV team [reports](https://github.com/opencv/opencv/wiki/OpenCV-5.1#updated-dnn-module){:target="_blank"} 0.80 ms for ResNet-50 (FP32 with TF32), against 0.88 ms for the CUDA provider of ONNX Runtime 1.31.

## Better ONNX support

The OpenCV team [measured the new engine](https://opencv.org/opencv-5-1-onnx-support/){:target="_blank"} against the official ONNX backend test suite: OpenCV 5.1 passes 1,745 of 2,033 tests (85.83%), up from 64.54% for OpenCV 5.0, and slightly more than ONNX Runtime 1.32. The team is open about the limits of this number: part of the jump comes from an update of the test adapter between the two runs, and passing a test doesn't mean every model runs.

Don't compare these numbers with the 80%+ in my [OpenCV 5.0 post](/posts/opencv5-released/): that was operator coverage, the share of ONNX operators that the engine implements, while this is the share of tests that it passes.

{% include figure popup=true image_path="/assets/images/opencv5/opencv51-onnx.png" alt="Bar chart of ONNX backend tests passed: OpenCV 5.0 64.54%, OpenCV 5.1 85.83%, ONNX Runtime 1.32 83.87%" caption="Data: [opencv.org](https://opencv.org/opencv-5-1-onnx-support/). Chart: myzhar.tech" %}

Among the new operators: FP8, FP4 and INT4 casts, 16-bit quantization, attention layers with key/value caches, and `ImageDecoder`, which decodes JPEG images inside the ONNX graph. For language models, the new `Net::reserveKVCache()` preallocates the attention cache.

## The rest of the release

- **Arrays**: NumPy-style broadcasting in arithmetic, comparison and math functions, fused element-wise expressions with `cv::texpr`, FP8 matrix types, and many N-D operations (`concat`, `split`, `slice`, `squeeze`, `reshape` and more).
- **Tracking**: `cv::linearAssignment()` solves assignment problems, like matching tracks to detections.
- **3D**: `cv::viz3d`, an OpenGL visualizer for meshes, point clouds, RGB-D frames and camera trajectories (build with `WITH_OPENGL=ON`); a loader for 3D Gaussian Splatting files; more point-cloud processing; and monocular visual odometry with `cv::slam::VisualOdometry`.
- **Image processing**: HarfBuzz text rendering, with proper support for complex scripts, plus alpha compositing and Oklab color conversions.
- **Video**: an API and a tool to list the connected cameras (Aravis industrial cameras included), encoder controls for FFmpeg and GStreamer, and FFmpeg 9.0 support.
- **Calibration**: hand-eye calibration is available again in Python, after being missing in 5.0.
- **Performance**: new AVX-512, AVX-VNNI and RISC-V vector kernels, plus an optional ArmPL backend and an updated KleidiCV for Arm, Windows on Arm included.

## What breaks when upgrading to OpenCV 5.1

Most code written for 5.0 builds and runs without changes, but check the [cleanup list](https://github.com/opencv/opencv/wiki/OpenCV-5.1#cleanup){:target="_blank"} before upgrading:

- **DNN engines**: `ENGINE_CLASSIC` and `ENGINE_NEW` are removed. Use `ENGINE_AUTO`, the default, or `ENGINE_OPENCV`.
- **Engine numbers**: if you set `OPENCV_FORCE_DNN_ENGINE`, `1` now selects the OpenCV engine and `2` selects ONNX Runtime. In 5.0, `1` was the classic engine.
- **TensorFlow importer**: removed. Convert TensorFlow models to ONNX, for example with tf2onnx. ONNX and TFLite models still load directly.
- **Comma initializer**: `Mat_` and `Matx` no longer support the `<<` syntax.
- **Silent changes**: `Net::forward()` now returns FP16 or BF16 data when the model declares it, and in Python large `int64` arrays are no longer truncated to 32 bits.

My [OpenCV 5 installation tutorial](/tutorials/opencv/installing-opencv5-cuda-ubuntu/) was tested with 5.0.0, where CUDA inference uses the classic engine, so its engine settings don't apply to 5.1. I'll update it, and the [YOLO with CUDA tutorial](/tutorials/opencv/yolo-object-detection-cuda/), after testing 5.1.
