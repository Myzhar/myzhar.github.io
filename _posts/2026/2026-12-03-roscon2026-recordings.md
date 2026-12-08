---
title: "ROSCon Global 2026 Recordings, My Talk Included"
last_modified_at: 2026-12-04 19:59:46 +01:00
description: "The ROSCon Global 2026 talks from Toronto are free on Vimeo. My lightning talk on ROS 2 middleware and stereo point clouds starts at 13:25."
excerpt: "The ROSCon Global 2026 recordings are on Vimeo, ad-free, including my lightning talk \"Where Did My Point Cloud Go?\" on ROS 2 and stereo camera data."
date: 2026-12-03 10:00:00 +01:00
author: "Walter Lucetti"
layout: single
classes: single
toc: true
breadcrumbs: false

sitemap: true
noindex: false

header:
  teaser: /assets/images/events/ROSCon2026/roscon2026-lightning-talk-title.jpg
  og_image_alt: "ROSCon 2026 lightning talk title slide 'Where Did My Point Cloud Go?' by Walter Lucetti, with StereoLabs and Ouster logos"
  overlay_image: /assets/images/events/ROSCon2026/roscon2026-lightning-talk-title.jpg
  overlay_filter: "0.5"
  actions:
    - label: "Watch my talk"
      url: "https://vimeo.com/1233903312#t=805s"
      target: _blank
    - label: "All ROSCon 2026 talks"
      url: "https://vimeo.com/showcase/12459077"
      target: _blank

categories:
  - "News"
tags:
  - "ROS 2"
  - "Middleware"
  - "Conferences"
---

The recordings of **ROSCon Global 2026**, held in Toronto from September 22nd to 24th, are now online. Open Robotics [announced them on ROS Discourse](https://discourse.openrobotics.org/t/recordings-now-available-for-roscon-global-2026-in-toronto/59071){:target="_blank"}: every talk is available ad-free on Vimeo, thanks to the support of AMD, and the videos will also be added to the [ROSCon website](https://roscon.ros.org/2026/){:target="_blank"} in the coming weeks.

If you couldn't be in Toronto, or you were there but stuck at a booth like me for half of the sessions, this is the right moment to catch up. The [full ROSCon 2026 showcase](https://vimeo.com/showcase/12459077){:target="_blank"} collects all the talks in one place.

## My lightning talk: "Where Did My Point Cloud Go?"

My main-stage lightning talk is in the first lightning talks session, sponsored by Qualcomm, and **starts at 13:25**. The player below opens directly at the right point:

{% include video id="1233903312" provider="vimeo" start="805" title="ROSCon Global 2026, Lightning Talks 1: Where Did My Point Cloud Go?" %}

In five minutes I tried to answer a question I read every week in support tickets: why does RViz, or your application, stop receiving the point cloud of a [StereoLabs](https://www.stereolabs.com/){:target="_blank"} [ZED camera](https://www.stereolabs.com/store/collections/cameras){:target="_blank"} as soon as you leave the default configuration? A single HD1200 XYZRGBA point cloud is about **36 MB**, and the [ZED ROS 2 Wrapper](https://github.com/stereolabs/zed-ros2-wrapper){:target="_blank"} can publish it up to 60 times per second; the default ROS 2 middleware settings were simply not designed for that.

The talk covers two fixes and one principle:

1. **Cyclone DDS, tuned for big messages**: kernel buffers and middleware settings sized for what you are actually going to send.
2. **Zenoh, if you don't love DDS**: TCP transport, a router instead of multicast discovery, and one QoS trap to know about with `KEEP_LAST`.
3. **Send less data before tuning the wire**: lower the publishing rates, compress, and downscale preview streams.

The details, with the slides, are in my [ROSCon Global 2026 event page](/events/2026/roscon2026/), and you can [download the slides (PDF)](/assets/docs/events/ROSCon2026_Lightning_StereoLabs_Walter_Lucetti.pdf){:target="_blank"}. The talk is based on two pages of the ZED ROS 2 documentation, where every configuration is described with copy-and-paste commands:

- [DDS and Network Tuning for ROS 2](https://docs.stereolabs.com/docs/integrations/ros-2/dds-and-network-tuning){:target="_blank"}: changing the DDS middleware, tuning for large messages, MTU size, compressed topics and lighter preview data.
- [Stereo Node Frequency Tuning](https://docs.stereolabs.com/docs/integrations/ros-2/node-frequency-tuning){:target="_blank"}: minimizing end-to-end latency, optimizing CPU usage and tuning the output frequency of each topic.

## Also in the same session: Isaac ROS 5

A few minutes later in the same session, at **22:50**, my friend **[Raffaello Bonghi](https://rnext.it/){:target="_blank"}** gave a lightning talk about **NVIDIA Isaac ROS 5**. Raffaello works at NVIDIA, is a fellow member of Pizza Robotics, and was one of the organisers of [ROSCon Italia 2026](/events/2026/roscon-italia-2026/). If you run ROS 2 on NVIDIA Jetson, it's worth the five minutes: [watch Raffaello's talk on Vimeo](https://vimeo.com/1233903312#t=1370s){:target="_blank"}.

## Going deeper

Five minutes are enough to show the fixes, not to explain why they work. If you want the background, two of my tutorials cover it step by step:

- [Understanding the ROS 2 communication middleware](/tutorials/ros2/understanding-ros2-middleware/): DDS, RMW implementations and Zenoh.
- [Understanding ROS 2 QoS](/tutorials/ros2/understanding-ros2-qos/): reliability, history, depth and why they matter for large messages.

## Next stop: Kraków

ROSCon Global 2027 will be held in **Kraków, Poland, from October 12th to 14th, 2027**. See you there, hopefully with a few fewer dropped point clouds.
