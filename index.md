---
layout: splash
title: "Myzhar & MyzharBot - Robotics, Vision & AI"
description: "Robotics and AI lab of Walter Lucetti: hands-on ROS 2 tutorials, stereo vision, NVIDIA Jetson, CUDA and 3D printing, from concept to working hardware."
excerpt: "Beyond Perception / Beyond Robotics"
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/background.jpg
  actions:
  - label: ":link: Follow Me"
    url: "https://linktr.ee/myzhar"
  - label: ":robot: MyzharBot Project"
    url: "/projects/myzharbot/"
  - label: ":turtle: ROS 2 Projects"
    url: "/projects/ros2/"
  - label: ":turtle: ROS 2 Tutorials :book:"
    url: "/tutorials/ros2/"
  - label: ":eyes: OpenCV Tutorials :book:"
    url: "/tutorials/opencv/"

intro:
  - excerpt: "**Welcome to my personal lab space!**<br/>I'm Walter 'Myzhar' Lucetti, a Computer Engineer who loves robotics.<br/>This is where my robots come alive. It's a place fueled by code, sensors, and my endless curiosity about machines that can see and think for themselves. Here, you'll find my hands-on tutorials, in-depth guides, and honest stories from my projects. I dive into everything from **ROS 2** and stereo vision to **NVIDIA® Jetson**, **CUDA**, **3D printing**, and **AI**... always keeping things grounded in real hardware and the actual problems I'm trying to solve."

featured_tutorials:
  - image_path: /assets/images/ros2/understanding-ros2-qos.jpg
    alt: "ROS 2 QoS tutorial"
    title: '<a href="/tutorials/ros2/understanding-ros2-qos/" rel="permalink">ROS 2 QoS</a>'
    excerpt: "Why your nodes aren't talking: every Quality of Service policy, compatibility rules and how to tune them."
    url: "/tutorials/ros2/understanding-ros2-qos/"
    btn_label: "Read"
    btn_class: "btn--info"
  - image_path: /assets/images/ros2/ros2-lifecycle-nodes.jpg
    alt: "ROS 2 lifecycle nodes tutorial"
    title: '<a href="/tutorials/ros2/ros2-lifecycle-nodes/" rel="permalink">ROS 2 Lifecycle Nodes</a>'
    excerpt: "The managed node state machine from first principles, and how Nav2 and real drivers use it."
    url: "/tutorials/ros2/ros2-lifecycle-nodes/"
    btn_label: "Read"
    btn_class: "btn--info"
  - image_path: /assets/images/tutorials/opencv5_cuda_install/opencv5-cuda-install-banner.svg
    alt: "OpenCV 5 with CUDA tutorial"
    title: '<a href="/tutorials/opencv/installing-opencv5-cuda-ubuntu/" rel="permalink">OpenCV 5 with CUDA</a>'
    excerpt: "Build OpenCV 5 from source on Ubuntu 24.04 with CUDA and the DNN backend, and verify it really works."
    url: "/tutorials/opencv/installing-opencv5-cuda-ubuntu/"
    btn_label: "Read"
    btn_class: "btn--info"
  - image_path: /assets/images/tutorials/yolo_opencv_cuda/yolo-opencv-cuda-banner.svg
    alt: "YOLO with OpenCV DNN and CUDA tutorial"
    title: '<a href="/tutorials/opencv/yolo-object-detection-cuda/" rel="permalink">YOLO with OpenCV and CUDA</a>'
    excerpt: "Real-time object detection with a COCO-trained YOLO model, OpenCV DNN and an NVIDIA GPU, in Python and C++."
    url: "/tutorials/opencv/yolo-object-detection-cuda/"
    btn_label: "Read"
    btn_class: "btn--info"

feature_row:
  - image_path: /assets/images/robots_default.jpg
    alt: "projects"
    title: "Projects"
    excerpt: "MyzharBot and other robotics, computer vision, and AI projects. From concept to hardware."
    url: "/projects/"
    btn_label: "Explore"
    btn_class: "btn--warning"
  - image_path: /assets/images/post_default.jpg
    alt: "tutorials"
    title: "Tutorials"
    excerpt: "Deep‑dive guides on ROS 2, stereo vision, NVIDIA Jetson, CUDA, 3D printing, and more."
    url: "/tutorials/"
    btn_label: "Learn"
    btn_class: "btn--info"
  - image_path: /assets/images/events_default.jpg
    alt: "events"
    title: "Events"
    excerpt: "Workshops, conferences, and meetups where you can find Myzhar and the MyzharBot."
    url: "/events/"
    btn_label: "Upcoming"
    btn_class: "btn--success"

---

{% include feature_row id="intro" type="center" %}

<h2 class="feature__title">Featured Tutorials</h2>

<div class="featured-tutorials">
{% include feature_row id="featured_tutorials" %}
</div>

<style>
  .featured-tutorials .feature__wrapper { display: flex; flex-wrap: wrap; gap: 1.5em; }
  .featured-tutorials .feature__item { float: none; width: 100%; margin: 0; }
  .featured-tutorials .archive__item-teaser { aspect-ratio: 2 / 1; overflow: hidden; }
  /* Same-height cards with the Read button aligned at the bottom */
  .featured-tutorials .feature__item { display: flex; }
  .featured-tutorials .archive__item { display: flex; flex-direction: column; width: 100%; }
  .featured-tutorials .archive__item-body { display: flex; flex-direction: column; flex: 1; }
  .featured-tutorials .archive__item-excerpt { flex: 1; }
  .featured-tutorials .archive__item-body > p:last-child { margin-bottom: 0; }
  .featured-tutorials .archive__item-title a { text-decoration: none; }
  .featured-tutorials .archive__item-title a:hover { text-decoration: underline; }
  .featured-tutorials .archive__item-teaser img { width: 100%; height: 100%; object-fit: cover; object-position: center; }
  @media (min-width: 48em) { .featured-tutorials .feature__item { width: calc(50% - 0.75em); } }
  @media (min-width: 80em) { .featured-tutorials .feature__item { width: calc(25% - 1.125em); } }
</style>

{% include latest_posts %}

{% include feature_row %}
