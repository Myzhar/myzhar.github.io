---
title: "Maker Faire Rome 2015"
last_modified_at: 2026-12-19 00:38:59 +01:00
description: "Maker Faire Rome 2015, the European Edition: the debut of MyzharBot v4, demonstrating the uNav motor control board at the Officine Robotiche stand."
excerpt: "The debut of MyzharBot v4 at the Officine Robotiche stand, demonstrating the uNav motor control board. With 4UDE on top, it looked like Wall-E."
author: "Walter Lucetti"
date: 2015-10-16 00:00:00 +02:00
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/projects/myzharbot/v4/makerfaire-2015-settorezero.jpg
  teaser: /assets/images/projects/myzharbot/v4/makerfaire-2015-myzharbot-v4.jpg
  og_image_alt: "Tracked robot with a transparent acrylic body, a ZED stereo camera and antennas, beside Officine Robotiche posters"
  actions:
    - label: "Maker Faire Rome 2015"
      url: "https://makerfairerome.eu/edizioni/edizione-2015/"
      target: _blank
layout: single
classes: single
breadcrumbs: false

gallery:
    - url: /assets/images/events/MakerFaireRome2015/makerfaire-2015-myzharbot-v4-packed.jpg
      image_path: /assets/images/events/MakerFaireRome2015/makerfaire-2015-myzharbot-v4-packed.jpg
      alt: "MyzharBot v4 packed in an open suitcase with a keyboard and the accessories"
      title: "Packed and ready to go, 16 October 2015"
    - url: /assets/images/events/MakerFaireRome2015/makerfaire-2015-myzharbot-v4-poster.jpg
      image_path: /assets/images/events/MakerFaireRome2015/makerfaire-2015-myzharbot-v4-poster.jpg
      alt: "MyzharBot v4 with its transparent chassis in front of the Maker Faire European Edition poster with a red rocket"
      title: "MyzharBot v4 at Maker Faire Rome 2015"
    - url: /assets/images/projects/myzharbot/v4/makerfaire-2015-settorezero.jpg
      image_path: /assets/images/projects/myzharbot/v4/makerfaire-2015-settorezero.jpg
      alt: "MyzharBot v4 on the table of the Officine Robotiche stand, next to the group posters"
      title: "MyzharBot v4 at the Officine Robotiche stand (photo by Giovanni Bernardo, Settorezero)"
categories:
  - "Events"
tags:
  - "Computer Vision"
  - "Mobile Robots"
  - "Maker Faire"
  - "Stereo Vision"
---

From 16 to 18 October 2015, [MyzharBot v4](/projects/myzharbot/myzharbot-v4/) made its public debut at [Maker Faire Rome, The European Edition](https://makerfairerome.eu/edizioni/edizione-2015/){:target="_blank"}, which that year moved inside the Sapienza University campus in Rome. As in [2014](/events/2014/maker-faire-rome-2014/), I was at the stand of **Officine Robotiche**.

## A faire inside the university

2015 was the third edition of Maker Faire Rome, and the first one inside the historic campus of Sapienza University, after the Palazzo dei Congressi in 2013 and the Auditorium Parco della Musica in 2014. More than 600 exhibitors from all over the world filled the university buildings and avenues, and the organizers aimed to beat the 90,000 visitors of the previous year. Hosting the faire in a university was a strong message: the projects of makers, students and researchers side by side, from the first prototype to the finished product.

## Demonstrating uNav

MyzharBot v4 was there to demonstrate an application of **uNav**, the motor control board made by Officine Robotiche. The new robot had a transparent laser-cut chassis, new rubber tracks, and a [StereoLabs](https://www.stereolabs.com/){:target="_blank"} ZED stereo camera on top, which, for the occasion, wore a pair of red sunglasses.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v4/makerfaire-2015-myzharbot-v4.jpg" alt="MyzharBot v4 with red sunglasses on the ZED camera" caption="MyzharBot v4 is cool!" %}

## What was new in v4

MyzharBot v4 was designed to become an outdoor robot, and its debut at the faire showed the first results of that work:

- **A closed chassis**: the transparent laser-cut plastic frame protected the electronics and kept the tracks separated from the main bases, because the vibrations of the v3 tracks could cause failures in the electronics.
- **Stereo vision**: the Asus Xtion Pro Live of v3 projects infrared light, and the sun blinds it. The ZED stereo camera is passive, so it can see in 3D outdoors, under full sunlight.
- **New rubber tracks**: more aggressive than the old ones, they arrived in June 2015, and the new track frames followed in July.
- **A ROS driver for the ZED**: in August 2015 I started a small CUDA™-based ROS driver for the ZED camera on the Jetson™ TK1, still available on [GitHub](https://github.com/Myzhar/ros_simple_zed_cuda_driver){:target="_blank"}.

## MyzharBot + 4UDE = Wall-E

4UDE, the robot of my friend [Raffaello Bonghi](https://rnext.it/){:target="_blank"}, was at the stand too. Put it on top of MyzharBot v4, and the two robots together look a lot like Wall-E.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v4/makerfaire-2015-myzharbot-4ude.jpg" alt="4UDE standing on top of MyzharBot v4, looking like Wall-E" caption="MyzharBot + 4UDE = Wall-E" %}

The design story of v4, from the first renderings to the lessons learned, is on the [MyzharBot v4 page](/projects/myzharbot/myzharbot-v4/).

## Photos

{% include gallery caption="The last photo is by my friend [Giovanni Bernardo (CyB3rn0id)](https://www.settorezero.com/){:target='_blank'} of Settorezero." %}
