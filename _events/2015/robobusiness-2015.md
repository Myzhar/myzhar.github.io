---
title: "RoboBusiness 2015"
last_modified_at: 2026-12-04 20:36:02 +01:00
description: "RoboBusiness 2015 in Milan: my talk \"MyzharBot, ROS powered maker robotic platform\" and MyzharBot v3 at the Officine Robotiche stand."
excerpt: "My talk \"MyzharBot, ROS powered maker robotic platform\" in Milan, with MyzharBot and 4UDE at the Officine Robotiche stand."
author: "Walter Lucetti"
date: 2015-04-30 00:00:00 +02:00
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/projects/myzharbot/v3/robobusiness-2015.jpg
  teaser: /assets/images/projects/myzharbot/v3/robobusiness-2015.jpg
  og_image_alt: "Tracked robot with an RGB-D depth camera and two antennas on a red tablecloth, with business cards in front"
layout: single
classes: single
breadcrumbs: false

gallery:
    - url: /assets/images/events/RoboBusiness2015/robobusiness-2015-officine-robotiche-stand.jpg
      image_path: /assets/images/events/RoboBusiness2015/robobusiness-2015-officine-robotiche-stand.jpg
      alt: "The Officine Robotiche stand with a red table, a laptop and MyzharBot, next to the Officine Robotiche sign"
      title: "The Officine Robotiche stand, waiting for 4UDE"
    - url: /assets/images/projects/myzharbot/v3/IMG_20150430_103959.jpg
      image_path: /assets/images/projects/myzharbot/v3/IMG_20150430_103959.jpg
      alt: "MyzharBot seen from above next to a cup of coffee and a cake on the red table"
      title: "Coffee, robot and cakes... what else?"
categories:
  - "Events"
tags:
  - "ROS 1"
  - "Mobile Robots"
  - "Conferences"
---

On 30 April 2015 I was in Milan for **RoboBusiness 2015**, with a talk about MyzharBot in the session "Robotics enabling technology, platforms and standards". [MyzharBot v3](/projects/myzharbot/myzharbot-v3/) was on show in the exhibition area, at the **Officine Robotiche** stand, together with 4UDE, the robot of my friend [Raffaello Bonghi](https://rnext.it/){:target="_blank"}.

## RoboBusiness Europe in Milan

RoboBusiness Europe is a conference and networking event that connects robotics developers with investors and end users, with a focus on service robotics. The 2015 edition, the third one, took place on 29 and 30 April at the Atahotel Expo Fiera in Milan, as part of the first Milan Disruptive Week, together with events on the Internet of Things, wearable technologies and smart cities. The ROS-Industrial Consortium Europe held its annual meeting in the same venue the day before, and Expo Milano 2015 opened just one day after the end of the conference.

## My talk: "MyzharBot, ROS powered maker robotic platform"

The talk started from a simple question:

> Is it possible to perform research in robotics outside University or Industry in Italy?

MyzharBot is a robotic project born to study algorithms for autonomous navigation based on computer vision and 3D perception. In the talk I covered the origins and the motivation of the project, its evolution over the years, and how the ROS framework had boosted its development in the previous months. The story ended with NVIDIA® inviting me, just a few weeks earlier, to [GTC 2015](/events/2015/gtc-2015/) to demonstrate the NVIDIA® Jetson™ TK1 applied to autonomous mobile robotics.

### What the talk covered

The 31 slides followed the project from the very beginning:

- **History**: from my six months of post-degree research on SLAM in 2005, to the first contacts with Mauro Soligo of Katodo in 2010, through the wooden prototype of 2013, the first public appearance at [Officine Robotiche 2014](/events/2014/officine-robotiche-2014/), the arrival of the NVIDIA® Jetson™ TK1 and the invitation to [GTC 2015](/events/2015/gtc-2015/).
- **Mechanics**: the laser-cut bases, the track frames and the assembled chassis.
- **Electronics**: two levels. The low level controls power distribution, motors and simple sensors: the "Mickey Mouse" power filter, the RoboController v2 board by Mauro Soligo, the RoboPonte-MD dual motor driver and a DCDC-USB converter that gives the Jetson™ a clean 12 V supply. The high level is the Jetson™ TK1, "the most powerful brain for a mobile robot", which made real-time computer vision on an embedded board possible.
- **Software**: why I moved to ROS, the nodes running on the robot and the sensors they read.

The answer to "Why ROS?" was another question: *"Why reinvent the wheel?"* I could keep developing my own framework and solving computer science problems, or migrate to ROS and finally write the algorithms that make a robot autonomous.

[Download the slides (PDF)](/assets/docs/events/RoboBusiness2015-MyzharBot-Walter_Lucetti.pdf){: .btn .btn--info target="_blank"}

The same day Raffaello gave his own talk, "Smart robotics: easy way to build a new robot for all kind of applications", so Officine Robotiche had two voices on the RoboBusiness stage.

## At the stand

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v3/robobusiness-2015.jpg" alt="MyzharBot v3 on a red table at the RoboBusiness 2015 exhibition" caption="MyzharBot at RoboBusiness 2015 in Milan" %}

Between a coffee and a talk, MyzharBot rested on the red table of the stand, waiting for 4UDE to join it. A few weeks later MyzharBot was in Rome for [Officine Robotiche 2015](/events/2015/officine-robotiche-2015/).

## Photos

{% include gallery caption="RoboBusiness 2015 in Milan" %}
