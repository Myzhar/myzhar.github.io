---
title: "Maker Faire Rome 2014"
last_modified_at: 2026-12-05 13:26:02 +01:00
description: "Maker Faire Rome 2014, the European Edition: the first public appearance of MyzharBot v3, with its brand new ROS software, at the Officine Robotiche stand."
excerpt: "The first public appearance of MyzharBot v3 and its brand new ROS software, at the Officine Robotiche stand of Maker Faire Rome."
author: "Walter Lucetti"
date: 2014-10-03 00:00:00 +02:00
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/projects/myzharbot/v3/1412411166051.jpg
  teaser: /assets/images/projects/myzharbot/v3/1412411166051.jpg
  og_image_alt: "Tracked robot with an NVIDIA board under clear acrylic, two antennas and an Asus depth camera, on an exhibit table with posters"
  actions:
    - label: "Maker Faire Rome 2014"
      url: "https://makerfairerome.eu/edizioni/edizione-2014/"
      target: _blank
layout: single
classes: single
breadcrumbs: false

gallery:
    - url: /assets/images/projects/myzharbot/v3/2014-09-27.jpg
      image_path: /assets/images/projects/myzharbot/v3/2014-09-27.jpg
      alt: "MyzharBot v3 seen from above, with the Jetson TK1 in its transparent case and two WiFi antennas"
      title: "A few days before the faire, September 2014"
    - url: /assets/images/projects/myzharbot/v3/wp-1412263298162.jpg
      image_path: /assets/images/projects/myzharbot/v3/wp-1412263298162.jpg
      alt: "MyzharBot v3 alone on a table at the stand, in front of the Maker Faire banner"
      title: "Alone, waiting for the opening"
    - url: /assets/images/projects/myzharbot/v3/20141003_113432.jpg
      image_path: /assets/images/projects/myzharbot/v3/20141003_113432.jpg
      alt: "MyzharBot v3 next to another tracked robot on the stand table"
      title: "MyzharBot v3 and another tracked robot"
    - url: /assets/images/projects/myzharbot/v3/1412411317499.jpg
      image_path: /assets/images/projects/myzharbot/v3/1412411317499.jpg
      alt: "Close-up of the Jetson TK1 in its transparent case on top of MyzharBot v3"
      title: "The Jetson TK1 on board"
    - url: /assets/images/projects/myzharbot/v3/1412411486067.jpg
      image_path: /assets/images/projects/myzharbot/v3/1412411486067.jpg
      alt: "The Officine Robotiche stand with the Maker Faire European Edition banner"
      title: "The Officine Robotiche stand"
    - url: /assets/images/projects/myzharbot/v3/FB_IMG_14124184970043271.jpg
      image_path: /assets/images/projects/myzharbot/v3/FB_IMG_14124184970043271.jpg
      alt: "MyzharBot v3 on the table next to a Make Things Not Slides sticker"
      title: "Make things, not slides"
    - url: /assets/images/projects/myzharbot/v3/mf2014-tk1-on-board.jpg
      image_path: /assets/images/projects/myzharbot/v3/mf2014-tk1-on-board.jpg
      alt: "Close-up of the Jetson TK1 with its fan inside the transparent case on MyzharBot v3"
      title: "The Jetson TK1 on board, 4 October 2014"
    - url: /assets/images/projects/myzharbot/v3/mf2014-stand.jpg
      image_path: /assets/images/projects/myzharbot/v3/mf2014-stand.jpg
      alt: "The Officine Robotiche stand at Maker Faire Rome 2014 with MyzharBot v3 and another robot on the table"
      title: "The stand"
    - url: /assets/images/projects/myzharbot/v3/mf2014-group.jpg
      image_path: /assets/images/projects/myzharbot/v3/mf2014-group.jpg
      alt: "A group of friends posing at the Officine Robotiche stand of Maker Faire Rome 2014"
      title: "Friends at the stand"
categories:
  - "Events"
tags:
  - "ROS 1"
  - "NVIDIA Jetson"
  - "Mobile Robots"
  - "Maker Faire"
---

From 3 to 5 October 2014, MyzharBot was at [Maker Faire Rome, The European Edition](https://makerfairerome.eu/edizioni/edizione-2014/){:target="_blank"}, in the Auditorium Parco della Musica. It was not alone: it was there together with many other robots of **Officine Robotiche**, the same group that had brought it to [Officine Robotiche 2014](/events/2014/officine-robotiche-2014/) in April.

It was the first public appearance of [MyzharBot v3](/projects/myzharbot/myzharbot-v3/), with the new NVIDIA® Jetson™ TK1 on board, and I was thrilled to show its new capabilities.

## The second Maker Faire Rome

2014 was the second edition of Maker Faire Rome, and the first one at the Auditorium Parco della Musica, the music complex designed by Renzo Piano. Its halls and outdoor spaces became a "village of innovation" of about 70,000 square meters, with around 600 projects from all over the world, and the faire closed a whole Innovation Week that included the Open Hardware Summit. The final numbers were impressive: about 90,000 visitors, 15,000 of them children, against the 35,000 visitors of the first edition in 2013.

## From PandaBoard to Jetson TK1

The biggest change from [MyzharBot v2](/projects/myzharbot/myzharbot-v2/) was the brain. The PandaBoard ES, with its dual-core ARM Cortex-A9, gave way to the NVIDIA® Jetson™ TK1: a quad-core ARM Cortex-A15 with a 192-core Kepler GPU that can be programmed with CUDA™. For a robot built around computer vision, that GPU changed everything: image processing that was impossible on the PandaBoard could now run on board, in real time. The comparison between the two boards is on the [MyzharBot v3 page](/projects/myzharbot/myzharbot-v3/), and a few months later the Jetson TK1 took MyzharBot to [GTC 2015](/events/2015/gtc-2015/).

## A month of ROS

In the weeks before the faire I had very little time for the blog: I was writing C++ code full time for the migration of MyzharBot to ROS. By the faire, the ROS node that controls the robot through the RoboController board was ready, with a Modbus driver based on libmodbus, all the services to configure the robot, and all the status messages: telemetry, odometry and so on.

Functionally, MyzharBot could "only" be remote controlled over a distributed WiFi network, nothing more than what my old Qt-based SDK already did. The difference was the time: less than one month with ROS, against more than two years spent designing and writing the previous SDK. I first met Qt 4 and then learned to love Qt 5, but that was work for computer science lovers, not for robotics ones. I love computer science, but I love robotics even more.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v3/1412411166051.jpg" alt="Front view of MyzharBot v3 at the Maker Faire stand" caption="MyzharBot v3 at Maker Faire Rome 2014" %}

## Working live at the stand

The next steps were already planned: the Asus Xtion Pro for 3D vision, the ST iNemo-M1 Discovery board for the attitude of the robot, and the RoboDiscovery-F4, a project in collaboration with Katodo. Visitors of the stand could watch me working on these new phases live.

On the first morning, MyzharBot and I were alone at the stand, waiting for the opening.

## Photos

{% include gallery caption="MyzharBot v3 at Maker Faire Rome 2014" %}
