---
layout: splash
title: "Myzhar & MyzharBot - Robotics, Vision & AI"
last_modified_at: 2026-12-25 21:35:26 +01:00
description: "Robotics and AI lab of Walter Lucetti: hands-on ROS 2 tutorials, stereo vision, NVIDIA Jetson, CUDA and 3D printing, from concept to working hardware."
excerpt: "Beyond Perception / Beyond Robotics"
header:
  # overlay_color only makes the splash layout show a banner: home_hero below replaces it
  overlay_color: "#0d1117"
  og_image: /assets/images/home-og-2026.png
  og_image_alt: "MyzharBot logo, a smiling manga-style tracked robot on a dark card, next to the title Myzhar & MyzharBot and its tagline"

# Home page banner (_includes/home-hero.html)
home_hero:
  eyebrow: "Robotics · Computer Vision · AI"
  title: "Beyond Perception / Beyond Robotics"
  lead: "Hands-on ROS 2, OpenCV and CUDA tutorials and open source projects by Myzhar, tested on real robots with NVIDIA Jetson."
  primary:
    label: "Read my tutorials"
    url: "/tutorials/"
  secondary:
    label: "Explore my projects"
    url: "/projects/"
  link:
    label: "Follow me"
    url: "https://linktr.ee/myzhar"
  # Names from _data/tags.yml, each links to its section of /tags/
  tags: ["ROS 2", "Computer Vision", "OpenCV", "CUDA", "NVIDIA Jetson", "3D Printing"]
  image: /assets/images/home-hero-myzharbot-v1-v5.jpg
  image_width: 1686
  image_height: 720
  image_alt: "The five versions of MyzharBot: v1 to v4 in a 2 by 2 grid on the left, MyzharBot v5 from the rear on the right"
  # Each part of the collage links to its project page; x, y, w, h in % of the image
  image_links:
    - { label: "MyzharBot v1", url: "/projects/myzharbot/myzharbot-v1/", x: 0, y: 0, w: 28.17, h: 49.44 }
    - { label: "MyzharBot v2", url: "/projects/myzharbot/myzharbot-v2/", x: 28.65, y: 0, w: 28.17, h: 49.44 }
    - { label: "MyzharBot v3", url: "/projects/myzharbot/myzharbot-v3/", x: 0, y: 50.56, w: 28.17, h: 49.44 }
    - { label: "MyzharBot v4", url: "/projects/myzharbot/myzharbot-v4/", x: 28.65, y: 50.56, w: 28.17, h: 49.44 }
    - { label: "MyzharBot v5", url: "/projects/myzharbot/myzharbot-v5/", x: 57.3, y: 0, w: 42.7, h: 100 }
  caption: "**MyzharBot v1 to v5** · from 2012 to today"
  # Carousel with the newest posts, under the collage (wide screens only)
  latest_posts:
    title: "Latest posts"
    count: 5
    interval: 5  # seconds each post stays before the next one

intro:
  - title: "Welcome to my personal lab space!"
    excerpt: "I'm Walter 'Myzhar' Lucetti, a Computer Engineer who loves robotics. This is where my robots come alive. It's a place fueled by code, sensors, and my endless curiosity about machines that can see and think for themselves.\n\nHere, you'll find my hands-on tutorials, in-depth guides, and honest stories from my projects. I dive into everything from **ROS 2** and stereo vision to **NVIDIA® Jetson**, **CUDA**, **3D printing**, and **AI**... always keeping things grounded in real hardware and the actual problems I'm trying to solve."

# "Featured Tutorials" shows, at each visit, 1 random tutorial from the most visited third of the last
# 30 days, 2 from the middle third and 2 from the least visited third (_data/top_tutorials.yml, updated
# daily by .github/workflows/top-tutorials.yml). `featured: false` in a tutorial keeps it out.
# This list is shown instead when the data file is missing.
featured_tutorials_fallback:
  - "/tutorials/ros2/understanding-ros2-qos/"
  - "/tutorials/ros2/ros2-lifecycle-nodes/"
  - "/tutorials/opencv/installing-opencv5-cuda-ubuntu/"
  - "/tutorials/opencv/yolo-object-detection-cuda/"
  - "/tutorials/ros2/understanding-ros2-middleware/"

feature_row:
  - image_path: /assets/images/robots_default.jpg
    alt: "Rendering of MyzharBot v5, a yellow and black tracked robot with a stereo camera"
    title: "Projects"
    excerpt: "MyzharBot and other robotics, computer vision, and AI projects. From concept to hardware."
    url: "/projects/"
    btn_label: "Explore"
    btn_class: "btn--primary"
  - image_path: /assets/images/post_default.jpg
    alt: "Illustration of a glowing brain connected to a robot arm, a processor, a 3D printer and a small robot"
    title: "Tutorials"
    excerpt: "Deep‑dive guides on ROS 2, stereo vision, NVIDIA Jetson, CUDA, 3D printing, and more."
    url: "/tutorials/"
    btn_label: "Learn"
    btn_class: "btn--primary"
  - image_path: /assets/images/events_default.jpg
    alt: "Illustrated portrait of Walter at a Maker Faire stand with MyzharBot v5 and a monitor"
    title: "Events"
    excerpt: "Workshops, conferences, and meetups where you can find Myzhar and the MyzharBot."
    url: "/events/"
    btn_label: "Upcoming"
    btn_class: "btn--primary"

---

<!-- markdownlint-disable MD033 -->

<div class="home-intro">
{% include feature_row id="intro" %}
</div>

<h2 class="feature__title">Featured Tutorials</h2>

<div class="featured-tutorials">
{% include featured_tutorials %}
</div>

<style>
  .featured-tutorials .feature__wrapper { display: flex; flex-wrap: wrap; gap: 1.5em; }
  .featured-tutorials .feature__item { float: none; width: 100%; margin: 0; }
  .featured-tutorials .archive__item-teaser { aspect-ratio: 2 / 1; overflow: hidden; }
  /* Same-height cards with the Read button aligned at the bottom */
  .featured-tutorials .feature__item { display: flex; }
  .featured-tutorials .feature__item[hidden] { display: none; }
  .featured-tutorials .archive__item { display: flex; flex-direction: column; width: 100%; }
  .featured-tutorials .archive__item-body { display: flex; flex-direction: column; flex: 1; }
  .featured-tutorials .archive__item-excerpt { flex: 1; }
  .featured-tutorials .archive__item-body > p:last-child { margin-bottom: 0; }
  .featured-tutorials .archive__item-teaser img { width: 100%; height: 100%; object-fit: cover; object-position: center; }
  @media (min-width: 48em) { .featured-tutorials .feature__item { width: calc(50% - 0.75em); } }
  @media (min-width: 64em) { .featured-tutorials .feature__item { width: calc((100% - 3em) / 3); } }
  @media (min-width: 80em) { .featured-tutorials .feature__item { width: calc((100% - 6em) / 5); } }
</style>

{% include latest_posts %}

<div class="home-sections">
{% include feature_row %}
</div>
