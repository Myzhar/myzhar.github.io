---
title: "Officine Robotiche 2016"
last_modified_at: 2026-12-19 00:38:59 +01:00
description: "Officine Robotiche 2016 in Rome: my talk \"Robots that see like humans\" on real-time stereo vision with the StereoLabs ZED camera and the NVIDIA Jetson TX1."
excerpt: "My talk \"Robots that see like humans\": real-time stereo vision for mobile robots, with the ZED camera and the Jetson TX1."
author: "Walter Lucetti"
date: 2016-05-21 00:00:00 +02:00
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/events/OfficineRobotiche2016/robots-that-see-like-humans-title.png
  teaser: /assets/images/events/OfficineRobotiche2016/robots-that-see-like-humans-title.png
  og_image_alt: "Officine Robotiche title slide 'Robots that see like humans': Real Time Stereo Vision With ZED Camera on Nvidia Jetson"
layout: single
classes: single
breadcrumbs: false
gallery:
    - url: /assets/images/projects/myzharbot/v4/2016/v4-may-2016-top.jpg
      image_path: /assets/images/projects/myzharbot/v4/2016/v4-may-2016-top.jpg
      alt: "MyzharBot v4 from above with the new sprockets, the electronics and the ultrasonic sensors"
      title: "Ready for Rome, May 2016"
    - url: /assets/images/projects/myzharbot/v4/2016/v4-may-2016-front.jpg
      image_path: /assets/images/projects/myzharbot/v4/2016/v4-may-2016-front.jpg
      alt: "MyzharBot v4 from the front with the ZED camera and the ultrasonic sensors"
      title: "The ZED and the ultrasonic sensors"
    - url: /assets/images/projects/myzharbot/v4/2016/or2016-v4-floor.jpg
      image_path: /assets/images/projects/myzharbot/v4/2016/or2016-v4-floor.jpg
      alt: "MyzharBot v4 on the floor at Officine Robotiche 2016"
      title: "On the floor at the event"
    - url: /assets/images/projects/myzharbot/v4/2016/or2016-v4-closeup.jpg
      image_path: /assets/images/projects/myzharbot/v4/2016/or2016-v4-closeup.jpg
      alt: "Close-up of MyzharBot v4 on a red table at Officine Robotiche 2016"
      title: "MyzharBot v4 at the event"
    - url: /assets/images/projects/myzharbot/v4/2016/or2016-robots.jpg
      image_path: /assets/images/projects/myzharbot/v4/2016/or2016-robots.jpg
      alt: "MyzharBot v4 with other robots next to the Officine Robotiche banner"
      title: "With the other robots of Officine Robotiche"
categories:
  - "Events"
tags:
  - "Computer Vision"
  - "NVIDIA Jetson"
  - "Conferences"
  - "Stereo Vision"
---

On 21 and 22 May 2016, Rome hosted the yearly robotics event organized by **Officine Robotiche**, the non-profit association I was one of the founders of, as in [2014](/events/2014/officine-robotiche-2014/) and [2015](/events/2015/officine-robotiche-2015/). I gave a simple talk about artificial vision applied to robotics: a subject too often taken for granted, and much more complicated than it may seem.

## Robots that see like humans

This year the topic was **stereo vision**, and in particular real-time stereo vision applied to mobile robotics. In the talk I explained:

- how stereo vision works;
- the simplified mathematical models behind it;
- what was, for me, the best hardware to achieve real-time stereo vision on a robot: the ZED stereo camera by [StereoLabs](https://www.stereolabs.com/){:target="_blank"}, used with the NVIDIA® Jetson™ TX1.

The slides, "Robots that see like humans: real time stereo vision with ZED camera on NVIDIA Jetson", are still on [SlideShare](https://www.slideshare.net/slideshow/robots-that-see-like-humans-62332293/62332293){:target="_blank"}, with a few examples of code based on the ZED SDK.

{% include figure popup=true image_path="/assets/images/events/OfficineRobotiche2016/robots-that-see-like-humans-title.png" alt="Title slide of the talk Robots that see like humans, with the Officine Robotiche logo" caption="The title slide of my talk at Officine Robotiche 2016" %}

## Stereo vision in a nutshell

The idea behind stereo vision is the same one our eyes use. Two cameras, mounted side by side at a known distance called the **baseline**, look at the same scene from slightly different points of view. A point close to the cameras appears in very different positions in the left and right images; a far point appears almost in the same position. This difference, called **disparity**, is all we need: for rectified images, the depth of a point is

<!-- markdownlint-disable-next-line MD036 -->
*Z = f · B / d*

where *f* is the focal length in pixels, *B* the baseline and *d* the disparity. The hard part is finding, for every pixel of the left image, the matching pixel in the right image, and doing it fast enough for a moving robot. That is why the GPU matters: the ZED SDK computes the disparity of every pixel with CUDA™, and on the Jetson™ TX1, with its 256-core Maxwell GPU, a robot could finally have a dense depth map in real time, outdoors too, because a passive stereo camera is not blinded by the sun like an infrared depth sensor.

## MyzharBot v4

After [GTC 2016](/events/2016/gtc-2016/), Officine Robotiche was the next event for [MyzharBot v4](/projects/myzharbot/myzharbot-v4/), which was on show in Rome with its redesigned, 3D printed sprockets: very different from the version I had brought to San Jose a few weeks before.

{% include gallery caption="MyzharBot v4 at Officine Robotiche 2016" %}

Two years later, I joined StereoLabs: the ZED camera I recommended in this talk became my daily work.
