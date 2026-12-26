---
title: "New ROS 2 Tutorials: Workspaces and Multiple Machines"
last_modified_at: 2026-12-08 17:38:50 +01:00
description: "Two new tutorials join my ROS 2 series, on workspaces and on multiple machines, with four surprises I found testing networking on Jazzy and Lyrical."
excerpt: "How to build your own ROS 2 packages, and how to make nodes on different machines see each other: two new tutorials for the series."
date: 2026-12-08 17:00:00 +01:00
author: "Walter Lucetti"
layout: single
classes: wide
toc: false
breadcrumbs: false

sitemap: true
noindex: false

header:
  teaser: /assets/images/ros2/ros2-multi-machine-networking.jpg
  og_image_alt: "Multi-Machine ROS 2, Domain ID and Discovery title over the ROS 2 logo, with ROS_DOMAIN_ID settings and a laptop-robot link"
  overlay_image: /assets/images/ros2/ros2-multi-machine-networking.jpg
  overlay_flip: true
  overlay_filter: "0.5"
  actions:
    - label: "<i class='fas fa-book-open'></i> Browse the ROS 2 Tutorials"
      url: "/tutorials/ros2/"

categories:
  - "News"
tags:
  - "ROS 2"
  - "Workspaces & Packages"
  - "Networking"
---

*"Why does ROS 2 say my package doesn't exist?"* and *"Why can't my laptop see the topics of my robot?"* are the two questions I read most often from people who are learning ROS 2. In the last few days, two new tutorials have joined the [ROS 2 series](/tutorials/ros2/), one for each question.

Both questions point to the same hole in the series. The tutorials explained the concepts well, from the middleware to QoS and lifecycle nodes, but they never explained how a package and a workspace actually work: a couple of them asked you to run `ros2 pkg create` and `colcon build` and trust the result. A few also promised explanations that never arrived. So I wrote a plan to fix that, and these two tutorials are the first results.

## ROS 2 Workspaces, Packages and colcon

[**ROS 2 Workspaces, Packages and colcon Explained**](/tutorials/ros2/ros2-workspaces-packages-colcon/) opens the black box that the first tutorials of the series asked you to take on trust. It explains what the `src`, `build`, `install` and `log` folders are for, how workspaces stack on top of each other as **underlay** and **overlay**, and what sourcing a workspace really does to your environment.

Then it creates a C++ package and a Python package with `ros2 pkg create` and walks through the files that matter, with a close look at `CMakeLists.txt`, `setup.py` and `package.xml`. Along the way come `rosdep`, the `colcon` options you will need most often, and the error almost every beginner meets: `Package 'my_pkg' not found`. Once you know how sourcing works, you can diagnose it in seconds.

## ROS 2 on Multiple Machines

[**ROS 2 on Multiple Machines: ROS_DOMAIN_ID and Discovery**](/tutorials/ros2/ros2-multi-machine-networking/) starts where most robots end up sooner or later: the drivers on the robot, perception on a Jetson, RViz on a laptop, and `ros2 topic list` showing nothing. It keeps the promise I made in [Install ROS 2 on Ubuntu: Jazzy, Lyrical and Humble](/tutorials/ros2/installing-ros2/) to explain `ROS_DOMAIN_ID`, and then goes much further. It shows how discovery works without a master and how to limit or extend it with `ROS_AUTOMATIC_DISCOVERY_RANGE` and `ROS_STATIC_PEERS`. When multicast doesn't work, it covers three ways out: static peers, the Fast DDS Discovery Server and Zenoh.

The second half is about the traps that live outside your nodes: the firewall, machines with several network interfaces, Docker shared memory, WSL2 behind NAT, and mixed distributions on Jetson.

I tested every command in the tutorial on Jazzy and Lyrical, using Docker containers as separate machines for most of the tests. The WSL2 and Jetson steps come from the official documentation and from my own experience. A few results surprised me, and the tutorial explains each of them:

- An old environment variable that Lyrical now **silently ignores**, leaving nodes you thought were private visible to the other machines on your network.
- A Docker container that sees all the topics of the host and still receives no data.
- A discovery setup where `ROS_DOMAIN_ID` no longer keeps two robots apart.
- The classic talker and listener demo, which doesn't work between a Jazzy machine and a Lyrical one.

The tutorial ends with a troubleshooting checklist that I now use myself when two machines refuse to talk.

## Where to start

If `ros2 run` can't find your package, start with the [workspaces tutorial](/tutorials/ros2/ros2-workspaces-packages-colcon/). If your laptop can't see your robot, go straight to the [multi-machine one](/tutorials/ros2/ros2-multi-machine-networking/).

I also added a **Level** column to the table on the [ROS 2 tutorials page](/tutorials/ros2/), so you can see at a glance whether a tutorial belongs to the *Getting started*, *Core building blocks* or *Advanced* part of the series.

## What's next

Next on my list are your first publisher and subscriber in C++ and Python, then services and actions, and custom interfaces. Network setups vary a lot, so if you hit a failure that the troubleshooting checklist doesn't cover, [let me know](/contact/) and I'll add it.

Happy robotics programming! 🤖
