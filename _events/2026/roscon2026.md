---
title: "ROSCon Global 2026"
description: "ROSCon Global 2026 in Toronto: my main-stage lightning talk on ROS 2 middleware and stereo point clouds, the conference numbers and ROSCon 2027 in Kraków."
excerpt: "Three days in Toronto at ROSCon Global 2026 with Ouster and StereoLabs: my lightning talk on ROS 2 middleware and stereo point clouds, the numbers of the conference and the announcement of ROSCon Global 2027 in Kraków."
author: "Walter Lucetti"
date: 2026-09-12 00:00:00 +01:00
last_modified_at: 2026-12-03 21:31:39 +01:00
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/events/ROSCon2026/roscon2026-lightning-talk-title.jpg
  teaser: /assets/images/events/ROSCon2026/roscon2026-lightning-talk-title.jpg
  actions:
    - label: "ROSCon Global 2026"
      url: "https://roscon.ros.org/2026/"
      target: _blank
layout: single
classes: single
breadcrumbs: false

gallery:
    - url: /assets/images/events/ROSCon2026/roscon2026-welcome-banner.jpg
      image_path: /assets/images/events/ROSCon2026/roscon2026-welcome-banner.jpg
      alt: "ROSCon Global 2026 banners along the streets of downtown Toronto"
      title: "ROSCon Global 2026 banners along the streets of downtown Toronto"
    - url: /assets/images/events/ROSCon2026/roscon2026-toronto-sign.jpg
      image_path: /assets/images/events/ROSCon2026/roscon2026-toronto-sign.jpg
      alt: "The Toronto sign at Nathan Phillips Square"
      title: "The Toronto sign at Nathan Phillips Square"
    - url: /assets/images/events/ROSCon2026/roscon2026-photo-wall.jpg
      image_path: /assets/images/events/ROSCon2026/roscon2026-photo-wall.jpg
      alt: "At the ROSCon Global 2026 photo wall"
      title: "At the ROSCon Global 2026 photo wall"
    - url: /assets/images/events/ROSCon2026/roscon2026-numbers.jpg
      image_path: /assets/images/events/ROSCon2026/roscon2026-numbers.jpg
      alt: "ROSCon Global 2026 in numbers: 1000+ attendees, 40+ countries, 325+ companies"
      title: "ROSCon Global 2026 in numbers: 1000+ attendees, 40+ countries, 325+ companies"
    - url: /assets/images/events/ROSCon2026/roscon2026-krakow-2027.jpg
      image_path: /assets/images/events/ROSCon2026/roscon2026-krakow-2027.jpg
      alt: "Next stop announced at the closing: ROSCon Global 2027 in Kraków"
      title: "Next stop announced at the closing: ROSCon Global 2027 in Kraków"
    - url: /assets/images/events/ROSCon2026/roscon2026-toronto-skyline.jpg
      image_path: /assets/images/events/ROSCon2026/roscon2026-toronto-skyline.jpg
      alt: "The Toronto skyline at night, after the last day of the conference"
      title: "The Toronto skyline at night, after the last day of the conference"
categories:
  - "Events"
tags:
  - "ROS 2"
  - "Middleware"
  - "Conferences"
---

From September 22 to 24, 2026, I was in Toronto for [ROSCon Global 2026](https://roscon.ros.org/2026/){: target="_blank"}, representing [Ouster](https://ouster.com/){: target="_blank"} and [StereoLabs](https://www.stereolabs.com/){: target="_blank"}. It was my second ROSCon after [ROSCon 2025 in Singapore](/events/2025/roscon2025/), and the first since StereoLabs and Ouster combined lidar, stereo cameras, compute and perception software into one platform.

## Arriving in Toronto

The city made it clear from the start that ROSCon was in town: the ROSCon Global 2026 banners were hanging along the streets of downtown, a few blocks from the conference venue, the Sheraton Centre Toronto on Queen Street West. Right across from the venue is Nathan Phillips Square, with its big TORONTO sign.

{% include figure popup=true image_path="/assets/images/events/ROSCon2026/roscon2026-welcome-banner.jpg" alt="ROSCon Global 2026 banners along the streets of downtown Toronto" caption="ROSCon Global 2026 banners along the streets of downtown Toronto" %}

## The conference

ROSCon Global is the annual international conference of the ROS community, and this was its fifteenth edition. The first day was dedicated to workshops; the next two to talks, tutorials, Birds of a Feather sessions and the exhibition hall, where Ouster and StereoLabs were present together for the first time.

## My lightning talk: "Where Did My Point Cloud Go?"

On the main stage I gave a lightning talk about a problem I see every week in support tickets: **making ROS 2 middleware survive stereo camera data**. A single HD1200 XYZRGBA point cloud from a ZED camera is about **36 MB**, and the [ZED ROS 2 Wrapper](https://github.com/stereolabs/zed-ros2-wrapper){: target="_blank"} can publish it up to 60 times per second. With the default configuration, the middleware quietly drops it.

{% include figure popup=true image_path="/assets/images/events/ROSCon2026/roscon2026-lightning-talk-title.jpg" alt="Where Did My Point Cloud Go? Lightning talk title slide" caption="Where Did My Point Cloud Go? Making ROS 2 middleware survive stereo camera data" %}

In five minutes I presented two fixes and one principle:

1. **Cyclone DDS, configured.** Switch the RMW to `rmw_cyclonedds_cpp`, the one most extensively tested with the ZED ROS 2 Wrapper and reliable with Nav2. Large messages become UDP/IP fragments, so give the kernel room: shorter fragment timeout (`net.ipv4.ipfrag_time`), more reassembly memory (`net.ipv4.ipfrag_high_thresh`) and a larger receive buffer (`net.core.rmem_max`). Then tell Cyclone about it with a `cyclonedds.xml` that sets `SocketReceiveBufferSize` and `MaxMessageSize`, pointed to by `CYCLONEDDS_URI`. Apply it on every machine of the ROS 2 graph, and use MTU 9000 when the network cards support jumbo frames.

    {% include figure popup=true image_path="/assets/images/events/ROSCon2026/roscon2026-lightning-talk-cyclonedds.jpg" alt="Cyclone DDS validated configuration slide" caption="Option 1: Cyclone DDS with kernel and middleware tuning" %}

2. **Zenoh, if you don't love DDS.** `rmw_zenoh_cpp` runs over TCP, so the IP fragmentation problems of DDS don't exist and no sysctl tuning is needed; the default maximum message size is 1 GiB. Nodes talk to a router (`rmw_zenohd`, port 7447) instead of flooding the network with multicast. One trap to know: with the default `KEEP_LAST` QoS, Zenoh drops a message it can't push within 1 ms, so raise `wait_before_drop` or switch the publisher to `KEEP_ALL`. On a single machine, enable shared memory. Humble, Jazzy and Lyrical are supported, but every machine must run the same ROS 2 distribution.

    {% include figure popup=true image_path="/assets/images/events/ROSCon2026/roscon2026-lightning-talk-zenoh.jpg" alt="Zenoh configuration slide" caption="Option 2: Zenoh, with a router instead of multicast discovery" %}

3. **Before anything else, send less data.** Tune the node frequencies (`grab_frame_rate`, `grab_compute_capping_fps`, and the dynamic `pub_frame_rate`, `point_cloud_freq` and `sensors_pub_rate`), and shrink what you publish: compressed image topics, draco, zlib or zstd for point clouds, and a downscaled `pub_resolution` for preview streams. To check the result, trust the `/diagnostics` feedback rather than `ros2 topic hz`.

    {% include figure popup=true image_path="/assets/images/events/ROSCon2026/roscon2026-lightning-talk-send-less-data.jpg" alt="Send less data slide" caption="Send less data, then tune the wire" %}

Everything in the talk is documented, with copy-and-paste commands, in two pages of the ZED ROS 2 documentation: [DDS and Network Tuning for ROS 2](https://docs.stereolabs.com/docs/integrations/ros-2/dds-and-network-tuning){: target="_blank"} and [Stereo Node Frequency Tuning](https://docs.stereolabs.com/docs/integrations/ros-2/node-frequency-tuning){: target="_blank"}. If you want the background on DDS, RMW implementations and QoS, my tutorials on [the ROS 2 communication middleware](/tutorials/ros2/understanding-ros2-middleware/) and [ROS 2 QoS](/tutorials/ros2/understanding-ros2-qos/) cover it step by step.

The recording is now online: the talk starts at 13:25 of the first lightning talks session.

{% include video id="1233903312" provider="vimeo" start="805" title="ROSCon Global 2026, Lightning Talks 1: Where Did My Point Cloud Go?" %}

[Download the slides (PDF)](/assets/docs/events/ROSCon2026_Lightning_StereoLabs_Walter_Lucetti.pdf){: .btn .btn--info target="_blank"}

For the rest of the conference you could find me at the StereoLabs booth, #15, answering questions in person instead of in support tickets.

## ROSCon Global 2026 in numbers

The closing session gave a sense of how big the community has become:

| ROSCon Global 2026 | |
| --- | ---: |
| Attendees | 1000+ |
| Countries | 40+ |
| Companies | 325+ |
| Universities | 45+ |
| Sponsors | 58 |
| Exhibitors | 46 |

{% include figure popup=true image_path="/assets/images/events/ROSCon2026/roscon2026-numbers.jpg" alt="ROSCon Global 2026 in numbers" caption="ROSCon Global 2026 in numbers, from the closing session" %}

The closing also revealed the next host city: **ROSCon Global 2027 will be in Kraków, Poland**, a much shorter trip from Italy than Singapore or Toronto.

{% include figure popup=true image_path="/assets/images/events/ROSCon2026/roscon2026-krakow-2027.jpg" alt="ROSCon Global 2027 in Kraków" caption="ROSCon Global 2027 will take place in Kraków" %}

## Photos

{% include gallery caption="ROSCon Global 2026 in Toronto" %}
