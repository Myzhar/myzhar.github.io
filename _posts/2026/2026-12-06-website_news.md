---
title: "Website News: MyzharBot History, New Tutorials and Past Events"
last_modified_at: 2026-12-06 22:39:24 +01:00
excerpt: "A roundup of everything new on myzhar.tech: the pages brought back from my old website myzhar.com, from the MyzharBot history to SmarTC, four tutorials and eight past events, plus new pages about MyzharBot v5, recent events, almost 200 photos from my archive and a few improvements under the hood."
description: "What's new on myzhar.tech: pages restored from the old myzhar.com website (MyzharBot v1 to v4, SmarTC, tutorials, events 2014 to 2016, press) and new content (MyzharBot v5, Maker Faire 2023 and 2024, ROSCon 2026, photos from 2012 to 2026)."
date: 2026-12-06 22:00:00 +01:00
permalink: /posts/website-news-december-2026/
author: "Walter Lucetti"
layout: single
classes: single
toc: true
breadcrumbs: false

sitemap: true
noindex: false

header:
  teaser: /assets/images/projects/myzharbot/v5/makerfaire-2024-robot.jpg
  og_image_alt: "Side view of the yellow and black MyzharBot tracked robot, with red 3D printed parts, a lidar and two ZED X Mini stereo cameras on top"
  overlay_image: /assets/images/projects/myzharbot/v5/makerfaire-2024-robot.jpg
  overlay_filter: "0.5"

categories:
  - "Site Updates"
pinned_tags:
  - "Website"
tags:
  - "Mobile Robots"
  - "Website"
---

The last few weeks have been busy on myzhar.tech. Most of the new content comes from the backup of my old WordPress website, myzhar.com (the domain now redirects here), which I have been reviewing page by page: the best articles are now here, rewritten, updated and with their original pictures. The rest is brand new. Here is everything, in one place, split in two parts so you know where each page comes from.

## Brought back from the old website

These pages, and parts of pages, come from the backup of myzhar.com. Each one has been reviewed, corrected where my memory and the old text disagreed, and updated with what happened next.

### MyzharBot history

The [MyzharBot](/projects/myzharbot/) section now tells the story of my tracked robot from the first prototype, using the posts I wrote while I was building it:

- [**MyzharBot v1**](/projects/myzharbot/myzharbot-v1/): how it started, why tracks, the mechanics, the STM32 and Modbus control board, the Qt GUI and the lessons learned. It also has the [article](/projects/myzharbot/myzharbot-v1/#in-the-newspaper) that the Tuscan newspaper Il Tirreno published about it in January 2013. The "Mickey Mouse" power filter comes from the old website too, and it now has a new engineering analysis with frequency response, impedance and transient plots.
- [**MyzharBot v2**](/projects/myzharbot/myzharbot-v2/): the crowdfunding, the new chassis, RoboController v2 and a software framework written from scratch in Qt, with raw UDP image streaming. The people who backed the crowdfunding are [thanked](/projects/myzharbot/myzharbot-v2/#thanks-to-the-supporters).
- [**MyzharBot v3**](/projects/myzharbot/myzharbot-v3/): the NVIDIA® Jetson™ TK1 era, the 3D sensors and the trip to California. From the old posts come the [How it was built](/projects/myzharbot/myzharbot-v3/#how-it-was-built) section and the [2D laser scan extracted from the Asus Xtion depth image](/projects/myzharbot/myzharbot-v3/#seeing-in-3d).
- [**MyzharBot v4**](/projects/myzharbot/myzharbot-v4/): a new page, with the redesigned 3D printed sprockets and the [robust power connection for the Jetson™ TX1](/projects/myzharbot/myzharbot-v4/#a-robust-power-connection-for-the-jetson-tx1), a hack of the original power connector.

### Project: SmarTC

[**SmarTC, the Smart Thermal Camera**](/projects/smartc/) was born in 2017 for the BeagleBone Blue challenge with FLIR Lepton: a FLIR® Lepton3 thermal sensor paired with a single board computer, to give robots an intelligent thermal sensor. The page also describes the 3D printed case of the sensor, which you can now download for free on [MakerWorld](https://makerworld.com/en/models/44186-flir-lepton3-breakout-case){:target="_blank"}.

### Tutorials

- [**Ultrasonic Bumper Board**](/tutorials/electronics/ultrasonic-bumper-board/): HC-SR04 ultrasonic sensors on an STM32 Nucleo32 board, the obstacle detection board I designed for MyzharBot v4 and still use on v5. A ROS 2 driver is in progress.
- [**Exponential Weighted Average**](/tutorials/electronics/exponential-weighted-average/): a better and lighter alternative to the moving window average for filtering sensor data on microcontrollers.
- [**Tracking a Colored Ball with OpenCV and a Kalman Filter**](/tutorials/opencv/opencv-kalman-ball-tracker/): a complete tracker, from color segmentation to the Kalman prediction. The section on how to replace the color detector with an AI based one is new.
- [**Using a FLIR Lepton3 Thermal Camera with NVIDIA® Jetson**](/tutorials/electronics/flir-lepton-on-jetson/): this tutorial was already here; the new part from the old website is the 2020 Jetson Fever Control prototype, built with a [StereoLabs](http://www.stereolabs.com){:target="_blank"} [ZED 2](https://www.stereolabs.com/products/zed-2){:target="_blank"} camera.

### Past events

The [Events](/events/) section now goes back to 2014, with eight pages about the events where I showed MyzharBot:

- Officine Robotiche [2014](/events/2014/officine-robotiche-2014/), [2015](/events/2015/officine-robotiche-2015/) and [2016](/events/2016/officine-robotiche-2016/);
- Maker Faire Rome [2014](/events/2014/maker-faire-rome-2014/) and [2015](/events/2015/maker-faire-rome-2015/);
- NVIDIA® GTC [2015](/events/2015/gtc-2015/) and [2016](/events/2016/gtc-2016/);
- [RoboBusiness 2015](/events/2015/robobusiness-2015/).

### Press and mentions

The [About](/about/) page has a new [Press and Mentions](/about/#press-and-mentions) section, based on the old "MyzharBot around the world" page: articles, videos, interviews and talks about MyzharBot over the years, starting from the Il Tirreno article of January 2013.

## New content

These pages are new, written for myzhar.tech:

- [**MyzharBot v5**](/projects/myzharbot/myzharbot-v5/): the current robot. It covers the evolution of the 3D printed tracks, the power control panel, the ultrasonic sensors that see the mirrors and glass walls that stereo cameras and lidars miss, the tests with the Maytronics Dolphin tracks and the experiments I abandoned along the way.
- [**Maker Faire Rome 2023**](/events/2023/maker-faire-rome-2023/) and [**Maker Faire Rome 2024**](/events/2024/maker-faire-rome-2024/): MyzharBot v5 and v5.1 on show with the Pizza Robotics friends.
- [**ROSCon Italia 2026**](/events/2026/roscon-italia-2026/) and [**ROSCon Global 2026**](/events/2026/roscon2026/): complete recaps, with photos and the slides of my lightning talk. The recording of the talk is online too, as I wrote in [this post](/posts/roscon2026-recordings/).
- [**CUDA Compute Capability of Every NVIDIA GPU (Table)**](/tutorials/cuda/cuda-compute-capability/): now in sync with the NVIDIA® list of December 2026, with notes about CUDA™ 13.
- The [Electronics](/tutorials/electronics/) and [OpenCV](/tutorials/opencv/) tutorial indexes now suggest a learning path, so you know where to start and what to read next.

### From my photo archive

I went through my photo archive, year by year from 2012 to 2026, and added almost 200 photos and six short videos to the pages where they belong:

- the build of every MyzharBot version, from the first prototype with the PandaBoard ES and the drawings of my brother Diego, author of the MyzharBot logo, to the [Jetson™ TK1 sandwich](/projects/myzharbot/myzharbot-v3/#a-sandwich-for-the-jetson-tk1) of v3 and the uNavSB board of v4;
- the full story of [MyzharBot v5](/projects/myzharbot/myzharbot-v5/): the abandoned brushless experiment of 2018, the first track module of 2019, the first big sprocket of 2020, the linear track modules of 2021 and 2022, the first [navigation tests with Nav2](/projects/myzharbot/myzharbot-v5/#navigation-tests-with-nav2-2022), the preparation for Maker Faire Rome 2023, the power control panel of v5.1 and the latest tests with the Maytronics Dolphin tracks;
- the 3D printers behind the robot, from my first da Vinci Mini to the modified Ender 3 and the Bambu Lab P2S;
- [SmarTC](/projects/smartc/), from the first weeks of 2017 to the finished device;
- the [Jetson Fever Control](/tutorials/electronics/flir-lepton-on-jetson/#jetson-fever-control-with-a-zed-2-2020-prototype) prototype of 2020, with its user interface, and a new red case for the FLIR® Lepton3;
- the events of 2014, 2015 and 2016.

## Under the hood

A few improvements you may not notice at first sight:

- every page now shows its publication date and the date of its last update;
- the [3D printing projects](/projects/makerworld/) are grouped in a single page;
- embedded videos show a thumbnail with a Play button, and load only when you click it;
- cookie consent is now handled by Google's certified consent message, and the [privacy policy](/privacy/) has been fully reviewed;
- photo galleries load small thumbnails, and images load only when you scroll to them, so the pages with many photos are much lighter;
- a cookieless page view counter, GoatCounter, helps me understand which pages are useful without collecting personal data.

More content from the old website is still waiting to be reviewed, so stay tuned!
