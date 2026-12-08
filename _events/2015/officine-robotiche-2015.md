---
title: "Officine Robotiche 2015"
last_modified_at: 2026-12-05 13:26:02 +01:00
description: "The second Officine Robotiche in Rome, May 2015: MyzharBot v3 on show, my simple talk about SLAM and the uNav motor control board workshop."
excerpt: "The second edition of Officine Robotiche in Rome: MyzharBot v3 on show among the visitors and a simple talk about SLAM."
author: "Walter Lucetti"
date: 2015-05-23 00:00:00 +02:00
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/projects/myzharbot/v3/20150305_180031.jpg
  teaser: /assets/images/projects/myzharbot/v3/20150305_180031.jpg
  og_image_alt: "Front view of a tracked robot with an RGB-D depth camera mounted above an exposed computer board, cables and a battery"
layout: single
classes: single
breadcrumbs: false
gallery:
    - url: /assets/images/projects/myzharbot/v3/or2015-wandering-visitors.jpg
      image_path: /assets/images/projects/myzharbot/v3/or2015-wandering-visitors.jpg
      alt: "MyzharBot v3 driving on the wooden floor among the visitors, next to another robot"
      title: "Wandering among the visitors, 23 May 2015"
    - url: /assets/images/projects/myzharbot/v3/or2015-myzharbot-closeup.jpg
      image_path: /assets/images/projects/myzharbot/v3/or2015-myzharbot-closeup.jpg
      alt: "Close-up of MyzharBot v3 with the Asus Xtion Pro Live on top"
      title: "MyzharBot v3 at the event"
    - url: /assets/images/projects/myzharbot/v3/or2015-outdoor.jpg
      image_path: /assets/images/projects/myzharbot/v3/or2015-outdoor.jpg
      alt: "MyzharBot v3 outdoors next to a silver tracked robot"
      title: "Outside, with another tracked robot, 24 May 2015"
categories:
  - "Events"
pinned_tags:
  - "Conferences"
tags:
  - "Odometry & SLAM"
  - "Mobile Robots"
  - "Conferences"
---

On 23 and 24 May 2015 Rome hosted the second edition of **Officine Robotiche**, the robotics meeting organised by the association of the same name, which I was one of the founders of. A year after the [first edition](/events/2014/officine-robotiche-2014/), MyzharBot was on show again, now as [MyzharBot v3](/projects/myzharbot/myzharbot-v3/), but this time it did not stand still on a table: it wandered among the legs of the visitors, about 300 of whom were expected.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v3/20150305_180031.jpg" alt="MyzharBot v3 seen from the front, with the Asus Xtion Pro Live on top of the chassis" caption="MyzharBot v3 in March 2015, a couple of months before Officine Robotiche 2015" %}

{% include gallery caption="MyzharBot v3 at Officine Robotiche 2015" %}

## My talk: SLAM in simple words

During the two days, the people of Officine Robotiche held workshops to explain robotics in simple terms to robotics lovers. My talk was about **SLAM**, Simultaneous Localization And Mapping: what the SLAM problem is, how it can be solved, and why localization and mapping are so important for an autonomous robot. Just a few weeks before I had listed 2D and 3D SLAM as the next goals of MyzharBot, after [GTC 2015](/events/2015/gtc-2015/), so the topic was very close to my work on the robot.

## SLAM in a nutshell

SLAM looks like a chicken-and-egg problem. To know where it is, a robot needs a map of the environment; to build a map, it needs to know where it is when it takes each measurement. SLAM solves both at the same time: the robot moves, measures the world around it with its sensors (a laser scanner, a depth camera, a stereo camera), and estimates together its own pose and the position of what it sees, keeping track of the uncertainty of both.

The classic solutions follow two families. **Filter-based** methods, like the Extended Kalman Filter and the particle filters of FastSLAM and GMapping, update the estimate step by step as new data arrive. **Graph-based** methods store every pose and every measurement as nodes and constraints of a graph, and optimize the whole graph when the robot recognizes a place it has already visited: the **loop closure**, which corrects the drift accumulated along the way. In 2015 ROS already offered ready-to-use packages for both, and that is what made 2D and 3D SLAM a realistic goal for a maker robot like MyzharBot.

## The uNav workshop

The other highlight for me was the presentation of the **uNav** motor control board, the board that Officine Robotiche had pushed hard to create, and whose firmware MyzharBot was already running on its RoboController. [Raffaello Bonghi](https://rnext.it/){:target="_blank"} and Mauro Soligo presented it in a long and exhaustive workshop: Mauro explained how the hardware was designed and built, Raffaello the firmware, the communication protocol and how to control the board with the C/C++ SDK and the ROS driver node.

The first day also had line follower competitions for small robots, with prizes offered by Katodo and Makeblock.

## What came next

After Officine Robotiche 2015, MyzharBot v3.1.1 gave way to [MyzharBot v4](/projects/myzharbot/myzharbot-v4/), which made its debut at [Maker Faire Rome 2015](/events/2015/maker-faire-rome-2015/).
