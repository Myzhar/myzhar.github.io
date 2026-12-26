---
title: "New ROS 2 Tutorials: Custom Interfaces and Diagnostics"
last_modified_at: 2026-12-19 00:38:59 +01:00
description: "Write your own ROS 2 msg, srv and action files, then monitor the health of your robot with diagnostics. C++ and Python code, tested on Jazzy and Lyrical."
excerpt: "Define your own ROS 2 messages, services and actions, then let your nodes report their health with diagnostics, in C++ and Python."
date: 2026-12-18 23:30:00 +01:00
author: "Walter Lucetti"
layout: single
classes: wide
toc: false
breadcrumbs: false

sitemap: true
noindex: false

header:
  teaser: /assets/images/ros2/ros2-diagnostics.jpg
  og_image_alt: "ROS 2 logo above the title ROS 2 Diagnostics: Monitor the Health of Your Robot in glowing amber, with OK, WARN, ERROR, STALE icons and a status tree"
  overlay_image: /assets/images/ros2/ros2-diagnostics.jpg
  overlay_flip: true
  overlay_filter: "0.5"
  actions:
    - label: "<i class='fas fa-book-open'></i> Browse the ROS 2 Tutorials"
      url: "/tutorials/ros2/"

categories:
  - "News"
tags:
  - "ROS 2"
  - "C++"
  - "Python"
  - "Diagnostics"
---

Custom interfaces, as promised in the [last news post](/posts/new-ros2-tutorials-publisher-subscriber-services-actions/), are now online in the [ROS 2 series](/tutorials/ros2/), together with a second tutorial on ROS 2 diagnostics.

Both tutorials continue the **CPU monitoring** example of the previous ones, with working code in **C++** and **Python**. Every command and every terminal output in them comes from real runs on **Jazzy** and **Lyrical**.

## ROS 2 Custom Interfaces

[**ROS 2 Custom Messages, Services and Actions**](/tutorials/ros2/ros2-custom-interfaces/) shows how to write your own `.msg`, `.srv` and `.action` files, and when not to: start by looking for a standard type that already does the job.

The example is a `CpuStatus` message that a C++ node publishes and a Python node reads. It carries the load of each core, the temperature and a severity level, and a `SetCpuLimits` service changes the thresholds of the levels while the node runs. On the way, the tutorial covers the built-in types, arrays (fixed-size, bounded and unbounded), default values, constants, and the `std_msgs/Header` that every message with a measurement should carry.

Two things surprised me while testing:

- **Nothing checks the values by default.** A number out of range silently wraps, in C++ and in Python, and a bounded string can exceed its bound. Only Python can check the values, if you set `ROS_PYTHON_CHECK_FIELDS=1`.
- **Two different definitions of the same type raise no error.** With Fast DDS, a subscriber built from a different definition logs no warning: on Jazzy it reads the bytes with its own layout, and on Lyrical it receives nothing at all. Only the type hashes shown by `ros2 topic info -v` give the problem away.

An optional advanced section, with an animated diagram, follows a definition from the `.msg` file to the generated C, C++ and Python code, and then to the bytes that travel on the network.

## ROS 2 Diagnostics

A camera that drops frames or a disk that fills up rarely announces itself. [**ROS 2 Diagnostics: Monitor the Health of Your Robot**](/tutorials/ros2/ros2-diagnostics/) shows the standard way for your nodes to report it, with a level, a message and a list of values on the `/diagnostics` topic.

It uses `diagnostic_updater` to add diagnostics to the C++ node from the custom interfaces tutorial, including a check of the rate and the timestamps of its topic. Then you write a small disk space monitor in Python. `diagnostic_aggregator` groups all the reports into a tree, which `rqt_robot_monitor` shows at a glance, and the diagnostics panels of Foxglove show the raw reports, live or from a bag.

For me, the most useful feature of the aggregator is the **STALE** level: when a node crashes or hangs in a callback, its diagnostics stop arriving, and the aggregator turns that silence into a visible status. The tutorial shows how a STALE item changes the level of its group and of the whole robot, and the rules that are easy to get wrong when you write a node that reacts to those levels.

## Test yourself

Each tutorial closes with a short quiz, to find out what didn't stick before you move on.

## What's next

The next new tutorial of the series will cover executors and callback groups. The diagnostics tutorial already gives a preview: a slow diagnostic task delays the other callbacks of its node. If your robot fails in a way that the troubleshooting sections don't explain, [tell me](/contact/), and I'll add it.

Happy robotics programming! 🤖
