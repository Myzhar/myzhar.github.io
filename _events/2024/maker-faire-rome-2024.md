---
title: "Maker Faire Rome 2024"
last_modified_at: 2026-12-04 20:22:08 +01:00
description: "Maker Faire Rome 2024: MyzharBot v5.1 at the Pizza Robotics stand, with a new yellow and black body and AI fusion of 2D laser and 3D camera data."
excerpt: "MyzharBot v5.1 at the Pizza Robotics stand: a new yellow and black body, and AI to fuse laser scanner and 3D camera data for safe navigation."
author: "Walter Lucetti"
date: 2024-10-25 00:00:00 +02:00
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/projects/myzharbot/v5/makerfaire-2024-robot.jpg
  teaser: /assets/images/projects/myzharbot/v5/makerfaire-2024-robot-front.jpg
  og_image_alt: "Side view of the yellow and black MyzharBot tracked robot, with red 3D printed parts, a lidar and two ZED X Mini stereo cameras on top"
  actions:
    - label: "Maker Faire Rome 2024"
      url: "https://makerfairerome.eu/edizioni/edizione-2024/espositori/?bb=434"
      target: _blank
layout: single
classes: single
breadcrumbs: false

gallery:
    - url: /assets/images/projects/myzharbot/v5/makerfaire-2024-robot.jpg
      image_path: /assets/images/projects/myzharbot/v5/makerfaire-2024-robot.jpg
      alt: "MyzharBot v5 with the yellow and black body and the red track modules"
      title: "With the red tracks of 2023"
    - url: /assets/images/projects/myzharbot/v5/makerfaire-2024-stand.jpg
      image_path: /assets/images/projects/myzharbot/v5/makerfaire-2024-stand.jpg
      alt: "The yellow MyzharBot v5 on a table at the Maker Faire Rome 2024 stand"
      title: "At the Pizza Robotics stand"
categories:
  - "Events"
pinned_tags:
  - "Navigation"
tags:
  - "Navigation"
  - "Mobile Robots"
  - "Maker Faire"
---

From 25 to 27 October 2024, Maker Faire Rome moved to the Gazometro Ostiense, and MyzharBot was there again at the stand of **Pizza Robotics**, one year after its debut at [Maker Faire Rome 2023](/events/2023/maker-faire-rome-2023/). This time it was **MyzharBot v5.1**.

## A faire in a gasworks

The twelfth edition of Maker Faire Rome took place at the Gazometro Ostiense, a former industrial gasworks area in the heart of Rome, now turned into an innovation hub. More than 350 stands were split into three thematic areas: Innovation, Creativity and Discovery. Robotics had a special place: I-RIM 3D 2024, the event of the Italian Institute of Robotics and Intelligent Machines, ran in parallel to present the progress of Italian robotics research.

## What was new in v5.1

- **A new body**: yellow and black, with a status display on the front. The red track modules of 2023 stayed the same.
- **Smarter navigation**: the robot used AI to fuse the data of a 2D laser scanner and of 3D cameras, for safe navigation all around the robot.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v5/makerfaire-2024-robot-front.jpg" alt="Front view of MyzharBot v5.1 with the yellow and black body and the stereo camera" caption="MyzharBot v5.1 at Maker Faire Rome 2024" %}

The details of the new body, of the power control panel and of the ultrasonic sensors on board are on the [MyzharBot v5 page](/projects/myzharbot/myzharbot-v5/).

## A panel to power the robot safely

The most practical novelty of v5.1 was the **power control panel** on the front of the robot. It has a switch to recharge the battery without removing it from the robot, through an XT60 panel connector protected by a cap, and an LCD display that shows the charge status of the battery. The motors have their own switch, so I can turn on the control electronics and the NVIDIA® Jetson™ AGX Orin while the motors stay off, and test new software safely, with no power to the motors.

Below the panel, the ultrasonic sensors are always on board. They are driven by my old [Ultrasonic Bumper Board](/tutorials/electronics/ultrasonic-bumper-board/), designed for MyzharBot v4: stereo cameras and lidars cannot see some obstacles, like glass doors and mirrors, while sound bounces back from them.

## Pizza Robotics

As in 2023, I was at the stand with my friends of **Pizza Robotics**: [Giovanni Bernardo (CyB3rn0id)](https://www.settorezero.com/){:target="_blank"}, Giovanni Di Dio Bruno, [Raffaello Bonghi](https://rnext.it/){:target="_blank"}, Alessio Morale and Simone Tolomei. Our [exhibitor page](https://makerfairerome.eu/edizioni/edizione-2024/espositori/?bb=434){:target="_blank"} is on the Maker Faire Rome website.

## Photos

{% include gallery caption="MyzharBot v5.1 at Maker Faire Rome 2024" %}
