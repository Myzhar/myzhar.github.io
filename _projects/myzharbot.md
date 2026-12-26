---
title: "MyzharBot: an Open Source Robotic Platform"
menu_title: "MyzharBot"
last_modified_at: 2026-12-26 16:30:32 +01:00
description: "MyzharBot, my open source tracked robot since 2012: five versions, from Modbus motor boards to NVIDIA® Jetson, ROS and stereo vision navigation."
excerpt: "MyzharBot is an open source and open hardware robotic platform born to study sensor fusion algorithms for autonomous navigation"
author: "Walter Lucetti"
index: 1000
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/robots_default.jpg
  teaser: /assets/images/robots_default.jpg
  og_image_alt: "MyzharBot tracked robot with a yellow and black StereoLabs-branded body and a ZED stereo camera on top, lit in purple and orange"
layout: single
classes: wide
toc: false
sitemap: true
noindex: false
---

Welcome to **MyzharBot**, my main project since 2012! It's an open source and open hardware robotic platform that I started in order to study sensor fusion algorithms for autonomous navigation, and it's the project I keep coming back to whenever I want to try out a new sensor, a new algorithm, or a new piece of hardware on something real rather than in simulation.

## Why I built it

I didn't set out to build a commercial product; I wanted a physical robot I fully understood, from the mechanics to the firmware to the navigation stack, so I could experiment with sensor fusion without fighting someone else's black-box platform. Every iteration has been driven by a question I wanted to answer myself: how do I combine wheel odometry with an IMU without drifting, how far can a Jetson push real-time AI-driven navigation, how do I make the mechanics robust enough to survive my own testing. It also has tracks instead of legs for a reason: I prefer [robots that overcome human limits](/posts/beyond-humanoids/) to robots that copy us.

## How the project has evolved

I designed [MyzharBot v1](/projects/myzharbot/myzharbot-v1/) from scratch as a tracked platform, mostly to get the mechanics and low-level control right before touching anything autonomous. With [MyzharBot v2](/projects/myzharbot/myzharbot-v2/) I took my first real steps toward autonomy, improving the hardware and adding early autonomous capabilities. [MyzharBot v3](/projects/myzharbot/myzharbot-v3/) is the version I'm proudest of: powered by an NVIDIA® Jetson and advanced AI-driven navigation, it's also the robot that earned me the NVIDIA® Jetson™ Champion recognition. [MyzharBot v4](/projects/myzharbot/myzharbot-v4/) is honestly the version I'm least proud of: it had so many mechanical problems that it was almost unusable, and its page tells the hard lesson it taught me. I'm currently working on [MyzharBot v5](/projects/myzharbot/myzharbot-v5/), so check back for updates as I publish them.

## What you'll find in each version's writeup

For every version I document the mechanical design, the electronics and sensors I chose and why, the software stack running on board, and the specific problems I hit and how I solved them, rather than just showing a finished robot driving around. If you're building your own robotic platform and want to study sensor fusion or autonomous navigation on real hardware, I hope these writeups save you some of the trial and error I went through myself.

<!-- markdownlint-disable MD055 MD056 -->

## Work in progress

This is the robot I'm building now, with the parts of it that have their own page. These pages change as the work goes on.

| | Project | Description |
| :----: | :------: | :---------- |
| [![MyzharBot v5](/assets/images/projects/myzharbot/v5/makerfaire-2024-robot.jpg)](/projects/myzharbot/myzharbot-v5/) | [**MyzharBot v5**](/projects/myzharbot/myzharbot-v5/) | The current version. The 3D printable parts of the two tracks are already [on MakerWorld](https://makerworld.com/en/models/44175-myzharbot-v5-tracks){: target="_blank"}. |
| [![MyzharBot Motor and Sensor Control](/assets/images/projects/myzharbot/motor-control/motor-sensor-control-banner.jpg)](/projects/myzharbot/myzharbot-motor-control/) | [**Motor and Sensor Control**](/projects/myzharbot/myzharbot-motor-control/) | My STM32G474 board that replaces two boards: the Kangaroo x2 on the Sabertooth 2x32 and the ultrasonic bumper board. High resolution encoders, motor telemetry, obstacle and hole detection, and my own firmware. |
{: style="table-layout: fixed;" }

## Completed versions

The previous versions of MyzharBot. I no longer work on them, and their pages are the record of what I built and learned.

| | Version | Description |
| :----: | :------: | :---------- |
| [![MyzharBot v1](/assets/images/projects/myzharbot/v1/MyzharBot-v1.0.jpg)](/projects/myzharbot/myzharbot-v1/) | [**MyzharBot v1**](/projects/myzharbot/myzharbot-v1/) | The first version of MyzharBot, a tracked robot platform built from scratch to study sensor fusion for autonomous navigation. |
| [![MyzharBot v2](/assets/images/projects/myzharbot/v2/MyzharBot-v2.0.jpg)](/projects/myzharbot/myzharbot-v2/) | [**MyzharBot v2**](/projects/myzharbot/myzharbot-v2/) | First steps toward autonomous navigation, with improved hardware and early autonomous capabilities. |
| [![MyzharBot v3](/assets/images/projects/myzharbot/v3/MyzharBot-v3.1.jpg)](/projects/myzharbot/myzharbot-v3/) | [**MyzharBot v3**](/projects/myzharbot/myzharbot-v3/) | The robot that made me a Jetson™ Champion, powered by NVIDIA® Jetson and advanced AI-driven navigation. |
| [![MyzharBot v4](/assets/images/projects/myzharbot/v4/MyzharBot-v4.1.jpg)](/projects/myzharbot/myzharbot-v4/) | [**MyzharBot v4**](/projects/myzharbot/myzharbot-v4/) | The version with too many mechanical problems to be really usable. The lessons learned went straight into v5. |
{: style="table-layout: fixed;" }

<!-- markdownlint-enable MD055 MD056 -->

<style>
  table th:nth-child(1), table td:nth-child(1) { width: 20%; }
  table th:nth-child(2), table td:nth-child(2) { width: 25%; }
  table th:nth-child(3), table td:nth-child(3) { width: 55%; }
</style>
