---
title: "New ROS 2 Tutorials: Workspaces and Multiple Machines"
description: "Two new ROS 2 tutorials: workspaces, packages and colcon to fix \"Package not found\", and ROS 2 on multiple machines with ROS_DOMAIN_ID and discovery."
excerpt: "Two new ROS 2 tutorials: building your own packages with colcon, and making nodes on different machines talk, from ROS_DOMAIN_ID to Docker, WSL2 and Jetson."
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
  overlay_image: /assets/images/ros2/ros2-multi-machine-networking.jpg
  overlay_filter: "0.5"
  actions:
    - label: "<i class='fas fa-book-open'></i> Browse the ROS 2 Tutorials"
      url: "/tutorials/ros2/"

categories:
  - "News"
tags:
  - "ROS 2"
  - "Middleware"
---

Two new tutorials have joined the [ROS 2 series](/tutorials/ros2/) this week. They are very different from each other, but they answer the two questions I read most often from people who are learning ROS 2: *"why does ROS 2 say my package doesn't exist?"* and *"why can't my laptop see the topics of my robot?"*.

When I looked at the series as a whole, I noticed a gap. The tutorials explained the concepts well, from the middleware to QoS and lifecycle nodes, but they never showed how to build your own package, and a few of them promised explanations that never arrived. So I wrote a plan to fill those gaps, and these two tutorials are the first results.

## ROS 2 Workspaces, Packages and colcon

[**ROS 2 Workspaces, Packages and colcon Explained**](/tutorials/ros2/ros2-workspaces-packages-colcon/) opens the box that the first tutorials of the series asked you to trust. It explains what the `src`, `build`, `install` and `log` folders are for, how workspaces stack on top of each other as **underlay** and **overlay**, and what sourcing a workspace really does to your environment.

Then it creates a C++ package and a Python package with `ros2 pkg create`, and goes through every file they contain: `CMakeLists.txt`, `setup.py` and `package.xml`. It covers `rosdep`, the `colcon` options I use every day, and finally the error that every beginner meets: `Package 'my_pkg' not found`. Once you know how sourcing works, that error becomes a ten-second fix.

## ROS 2 on Multiple Machines

[**ROS 2 on Multiple Machines: ROS_DOMAIN_ID and Discovery**](/tutorials/ros2/ros2-multi-machine-networking/) starts where most robots end up sooner or later: the drivers on the robot, perception on a Jetson, RViz on a laptop, and `ros2 topic list` showing nothing. It finally keeps the promise I made in [Installing ROS 2](/tutorials/ros2/installing-ros2/) to explain the `ROS_DOMAIN_ID` variable, and it goes much further: how discovery works without a master, how to limit it with `ROS_AUTOMATIC_DISCOVERY_RANGE` and `ROS_STATIC_PEERS`, and what to do when multicast doesn't work, with static peers, the Fast DDS Discovery Server or Zenoh.

The second half is about the traps that are not really ROS 2 problems: the firewall, machines with several network interfaces, Docker shared memory, WSL2 behind NAT, and mixed distributions on Jetson.

I tested every ROS 2 command on Jazzy and Lyrical, using Docker containers as separate machines, and a few results surprised me:

- On Lyrical, the old `ROS_LOCALHOST_ONLY` variable is **silently ignored**, so nodes you thought were private are visible on the whole network.
- A container started with `--net=host --ipc=host` still receives no data from the host when it runs as `root`: it must also use the same user ID.
- With the Fast DDS Discovery Server, the domain ID doesn't isolate anything: every client of the same server sees every other one.
- The `demo_nodes_cpp` talker and listener don't talk between Jazzy and Lyrical, because the two distributions use different message types for `/chatter`.

The tutorial ends with a troubleshooting checklist that I now use myself when two machines refuse to talk.

## A small change to the series page

The table on the [ROS 2 tutorials page](/tutorials/ros2/) now has a **Level** column, so you can see at a glance whether a tutorial belongs to the *Getting started*, *Core building blocks* or *Advanced* part of the series.

## What's next

The next tutorials continue filling the gaps: writing your first publisher and subscriber in C++ and Python, services and actions, and custom interfaces. As always, every tutorial ends with a "Test your knowledge" quiz, so you can check what you learned before moving on.

Happy robotics programming! 🤖
