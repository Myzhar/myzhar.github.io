---
title: "ROSCon Italia 2026"
description: "The first Italian ROSCon, in Bologna, was an unexpected success: sold out, 150+ participants, 60+ companies. Numbers, talks and robots from the day."
excerpt: "The first Italian ROSCon, in Bologna, was an unexpected success: sold out, with 150+ participants. Numbers, talks and robots from a day with the Italian ROS 2 community."
author: "Walter Lucetti"
date: 2026-09-12 00:00:00 +01:00
last_modified_at: 2026-12-04 17:54:49 +01:00
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/events/ROSConItalia2026/teaser.jpg
  teaser: /assets/images/events/ROSConItalia2026/teaser.jpg
  actions:
    - label: "ROSCon Italia 2026"
      url: "https://roscon.ros.org/it/2026/"
      target: _blank
layout: single
classes: single
breadcrumbs: false

gallery:
    - url: /assets/images/events/ROSConItalia2026/roscon-italia-2026-banner.jpg
      image_path: /assets/images/events/ROSConItalia2026/roscon-italia-2026-banner.jpg
      alt: "The ROSCon Italia 2026 roll-up banner at the entrance"
      title: "The ROSCon Italia 2026 roll-up banner at the entrance"
    - url: /assets/images/events/ROSConItalia2026/roscon-italia-2026-numbers.jpg
      image_path: /assets/images/events/ROSConItalia2026/roscon-italia-2026-numbers.jpg
      alt: "ROSCon Italia 2026 in numbers: 150+ participants, 60+ companies, 16 universities and institutions, 6 countries"
      title: "ROSCon Italia 2026 in numbers: 150+ participants, 60+ companies, 16 universities and institutions, 6 countries"
    - url: /assets/images/events/ROSConItalia2026/roscon-italia-2026-pacman-rule.jpg
      image_path: /assets/images/events/ROSConItalia2026/roscon-italia-2026-pacman-rule.jpg
      alt: "The Pac-Man Rule: always leave a gap in the circle so newcomers can join the conversation"
      title: "The Pac-Man Rule: always leave a gap in the circle so newcomers can join the conversation"
    - url: /assets/images/events/ROSConItalia2026/roscon-italia-2026-agricultural-robotics.jpg
      image_path: /assets/images/events/ROSConItalia2026/roscon-italia-2026-agricultural-robotics.jpg
      alt: "Talk on agricultural robotics in the field and the Field Robot Event 2026"
      title: "Talk on agricultural robotics in the field and the Field Robot Event 2026"
    - url: /assets/images/events/ROSConItalia2026/roscon-italia-2026-mobile-manipulator-architecture.jpg
      image_path: /assets/images/events/ROSConItalia2026/roscon-italia-2026-mobile-manipulator-architecture.jpg
      alt: "Hardware and software architecture of an outdoor mobile manipulator"
      title: "Hardware and software architecture of an outdoor mobile manipulator"
    - url: /assets/images/events/ROSConItalia2026/roscon-italia-2026-mobile-manipulator.jpg
      image_path: /assets/images/events/ROSConItalia2026/roscon-italia-2026-mobile-manipulator.jpg
      alt: "A mobile manipulator in the exhibition area"
      title: "A mobile manipulator in the exhibition area"
    - url: /assets/images/events/ROSConItalia2026/roscon-italia-2026-rover.jpg
      image_path: /assets/images/events/ROSConItalia2026/roscon-italia-2026-rover.jpg
      alt: "A compact wheeled rover in the exhibition area"
      title: "A compact wheeled rover in the exhibition area"
categories:
  - "Events"
tags:
  - "ROS 2"
  - "Conferences"
---

On November 3, 2026, I was in Bologna for [ROSCon Italia 2026](https://roscon.ros.org/it/2026/){: target="_blank"}, the first official Italian event in the ROSCon series of local conferences, at the Hotel Regency Savoia. After two ROSCon Global editions abroad, in [Singapore](/events/2025/roscon2025/) and [Toronto](/events/2026/roscon2026/), it was a pleasure to meet the ROS community in my own country.

## Why I was there

I attended as a visitor for [StereoLabs](https://www.stereolabs.com), but for me this event was also a reunion. **[Raffaello Bonghi](https://rnext.it/){:target="_blank"}**, one of the organisers, is an old friend: we share a passion for robotics and are both part of **Pizza Robotics**, a group of Italian robotics enthusiasts. **Giovanni Di Dio Bruno**, another member of the group, was there too, as a speaker for Arduino.

And there was a nice jump back in time: **Mirko Ferrati**, one of the main organisers, worked on his bachelor thesis back in 2011, when I was working for Rekno and the Centro Gustavo Stefanini. Fifteen years later, we met again at the first Italian ROSCon, both still working with robots.

## The first Italian ROSCon, and an unexpected success

This was the first Italian ROSCon ever, and it turned out to be an unexpected success: the event was sold out, and the opening session started with the numbers of the day:

| ROSCon Italia 2026 | |
| --- | ---: |
| Participants | 150+ (sold out) |
| Companies | 60+ |
| Universities and research institutions | 16 |
| Countries | 6 |

{% include figure popup=true image_path="/assets/images/events/ROSConItalia2026/roscon-italia-2026-numbers.jpg" alt="ROSCon Italia 2026 in numbers" caption="The numbers of the first ROSCon Italia" %}

Sponsors included companies like NTT DATA, Reply, Bosch Rexroth, Arduino, Siemens, SECO and Fraunhofer: a good picture of how ROS 2 is now used in industry as well as in research.

## The Pac-Man Rule

One slide of the opening wasn't technical at all. The organisers reminded everyone of the **Pac-Man Rule**: when you talk in a group during the breaks, always leave a gap in the circle, so that newcomers can step in and join the conversation. A simple habit that says a lot about the ROS community: open and inclusive by design.

{% include figure popup=true image_path="/assets/images/events/ROSConItalia2026/roscon-italia-2026-pacman-rule.jpg" alt="The Pac-Man Rule slide" caption="The Pac-Man Rule: leave a gap in the circle for newcomers" %}

## Talks

The program covered the whole path from research to deployment. These are the three talks I enjoyed most:

- **robo-boy**, by Riccardo Franceschini and Gennaro Scarati. An open-source, console-inspired web app to monitor and control ROS 2 robots, designed to work well on a phone. I found it interesting as a lightweight alternative to RViz2 for the many situations where you just need to check a robot in the field, without a laptop and a full desktop setup.
- **RouterBridge_ROS: a new way to connect ROS 2 to microcontrollers**, by Giovanni Di Dio Bruno (Arduino). Connecting ROS 2 to the microcontroller that drives motors and reads sensors is a problem every robot builder meets sooner or later. I've solved it several times myself, starting from the serial protocol of the first [MyzharBot](/projects/myzharbot/), so it was good to see a cleaner approach built on Arduino's RouterBridge library.
- **ROBO&M: field robotics for the photovoltaic sector**, by Samuel Manfredi, Simone Fortuna and Michael Terzer (Fraunhofer Italia). An outdoor mobile manipulator for solar plants: a custom chassis with omnidirectional wheel modules, a robotic arm, and a sensor suite with IMU, GNSS with RTK, 3D lidar and stereo cameras, followed by results from outdoor tests. Of course I was especially pleased to see a multi-camera setup built on ZED stereo cameras working in a real outdoor application.

The program also included field robotics for agriculture, with a team presenting the robot they built for the Field Robot Event 2026 and what it takes to make a robot work among real crops instead of on a lab floor.

{% include figure popup=true image_path="/assets/images/events/ROSConItalia2026/roscon-italia-2026-mobile-manipulator-architecture.jpg" alt="Hardware and software architecture of an outdoor mobile manipulator" caption="Hardware and software architecture of an outdoor mobile manipulator" %}


## Robots in the hall

Between talks, the exhibition area had real robots to look at, from a mobile manipulator to a compact wheeled rover.

{% include figure popup=true image_path="/assets/images/events/ROSConItalia2026/roscon-italia-2026-rover.jpg" alt="A compact wheeled rover" caption="A compact rover in the exhibition area" %}

## My takeaway

Italy has a large ROS community: many university research groups and a growing number of interesting young companies building robots with ROS 2. Until now, though, it had no official ROS event of its own, and people met mostly abroad or at general robotics fairs. ROSCon Italia filled that gap, and the sold-out room showed how much it was needed. I hope it becomes a regular appointment, and I'll be happy to be there again next year.

## Photos

{% include gallery caption="ROSCon Italia 2026 in Bologna" %}
