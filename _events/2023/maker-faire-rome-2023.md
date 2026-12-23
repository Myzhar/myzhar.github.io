---
title: "Maker Faire Rome 2023"
last_modified_at: 2026-12-04 20:22:08 +01:00
description: "Maker Faire Rome 2023: the debut of MyzharBot v5, a fully 3D printed robot with an NVIDIA Jetson and a StereoLabs stereo camera, at the Pizza Robotics stand."
excerpt: "The debut of MyzharBot v5, fully 3D printed, with an NVIDIA Jetson and a StereoLabs stereo camera, at the Pizza Robotics stand."
author: "Walter Lucetti"
date: 2023-10-20 00:00:00 +02:00
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/projects/myzharbot/v5/makerfaire-2023-stand.jpg
  teaser: /assets/images/projects/myzharbot/v5/makerfaire-2023-robot.jpg
  og_image_alt: "Orange 3D printed tracked robot on a black case, beside ZED stereo cameras on a red stand at a Maker Faire Rome stand"
  actions:
    - label: "Maker Faire Rome 2023"
      url: "https://makerfairerome.eu/edizioni/edizione-2023/espositori/?bb=140"
      target: _blank
layout: single
classes: single
breadcrumbs: false

gallery:
    - url: /assets/images/projects/myzharbot/v5/makerfaire-2023-robot.jpg
      image_path: /assets/images/projects/myzharbot/v5/makerfaire-2023-robot.jpg
      alt: "MyzharBot v5 with red body, white top and the stereo camera on its mast"
      title: "Ready for Maker Faire Rome 2023"
    - url: /assets/images/projects/myzharbot/v5/makerfaire-2023-robot-side.jpg
      image_path: /assets/images/projects/myzharbot/v5/makerfaire-2023-robot-side.jpg
      alt: "Three-quarter view of the red MyzharBot v5 with the stereo camera"
      title: "MyzharBot v5, October 2023"
    - url: /assets/images/projects/myzharbot/v5/red-body-logo.jpg
      image_path: /assets/images/projects/myzharbot/v5/red-body-logo.jpg
      alt: "Close-up of the red body with the MyzharBot and Pizza Robotics logos printed in relief"
      title: "The MyzharBot and Pizza Robotics logos printed in the body"
    - url: /assets/images/projects/myzharbot/v5/makerfaire-2023-stand.jpg
      image_path: /assets/images/projects/myzharbot/v5/makerfaire-2023-stand.jpg
      alt: "The red MyzharBot v5 on a case at the Maker Faire Rome 2023 stand, next to the stereo camera demo"
      title: "At the Pizza Robotics stand"
categories:
  - "Events"
tags:
  - "Computer Vision"
  - "Mobile Robots"
  - "Maker Faire"
  - "Stereo Vision"
---

From 20 to 22 October 2023, Maker Faire Rome was at the Fiera di Roma, and [MyzharBot v5](/projects/myzharbot/myzharbot-v5/) made its debut there, at the stand of **Pizza Robotics**. My first Maker Faire Rome with MyzharBot was in [2014](/events/2014/maker-faire-rome-2014/); this time I brought a completely new robot.

## Back at the Fiera di Roma

The eleventh edition of Maker Faire Rome went back to the Fiera di Roma, its historic venue, and it was a big one: 7 pavilions and about 100,000 square meters of exhibition space, with more than 600 exhibitors, twice the 300 of the 2022 edition. Robotics and artificial intelligence were everywhere, together with digital manufacturing, the Internet of Things, an Ed Tech area for schools and a B2B area for startups and investors.

## MyzharBot v5

MyzharBot v5 is fully 3D printed, with an NVIDIA® Jetson™ as its brain and a [StereoLabs](https://www.stereolabs.com/){:target="_blank"} stereo camera as its main sensor. At the faire it used the 3D data from the camera to plan its route, set its speed to stay safe around people, and adjust its trajectory according to the kind of obstacles it detected.

<figure class="video-local">
  <video controls muted playsinline preload="none" poster="/assets/videos/projects/myzharbot/v5/makerfaire-2023-driving.jpg" style="width: 100%; max-height: 640px; background: #000;">
    <source src="/assets/videos/projects/myzharbot/v5/makerfaire-2023-driving.mp4" type="video/mp4">
  </video>
  <figcaption>MyzharBot v5 driving among the visitors at Maker Faire Rome 2023</figcaption>
</figure>

The red body even carries the MyzharBot and Pizza Robotics logos, printed in relief. The full story of the robot, from the first printed tracks of 2019 to the parts used at the faire, is on the [MyzharBot v5 page](/projects/myzharbot/myzharbot-v5/).

## Inside MyzharBot v5

Every choice in v5 comes from a lesson of the previous versions, in particular from the motor problems of [MyzharBot v4](/projects/myzharbot/myzharbot-v4/):

| Part | Choice |
| --- | --- |
| Chassis | Fully 3D printed, with metal inserts for robustness and TPU dampers |
| Main sensor | [StereoLabs](https://www.stereolabs.com/){:target="_blank"} ZED 2 stereo camera, for 2D and 3D vision |
| Motors | Two Micromotors e192-12-18 gearmotors |
| Motor driver | Sabertooth 2x32 dual 32 A driver, with a Kangaroo x2 motion controller |
| Encoders | Two AMT102-V quadrature encoders, for velocity control and wheel odometry |

The Sabertooth offers plenty of current headroom, and the Kangaroo closes the speed loop on the encoders, so the Jetson™ only has to send speed commands and can spend all its power on perception and navigation. The mechanics are designed in Onshape, and the [CAD project is public](https://cad.onshape.com/documents/50acc1b7a8077e4c66d50557/w/84be38947baf954e1690c6ee/e/338f26cf9fb7ff02372a65f8){:target="_blank"}.

## Pizza Robotics

**Pizza Robotics** was born from a few former members of Officine Robotiche, the association I had co-founded years before. I left it because I no longer agreed with some of its plans and decisions, and together with other ex members we started something lighter: a group that blends high spirits and goofing around with genuine, highly advanced amateur-level robotics. Pizza Robotics is the group I share with my friends [Giovanni Bernardo (CyB3rn0id)](https://www.settorezero.com/){:target="_blank"}, Giovanni Di Dio Bruno, [Raffaello Bonghi](https://rnext.it/){:target="_blank"}, Alessio Morale and Simone Tolomei. Our [exhibitor page](https://makerfairerome.eu/edizioni/edizione-2023/espositori/?bb=140){:target="_blank"} is still on the Maker Faire Rome website. One year later, MyzharBot was back with a new look at [Maker Faire Rome 2024](/events/2024/maker-faire-rome-2024/).

## Photos

{% include gallery caption="MyzharBot v5 at Maker Faire Rome 2023" %}
