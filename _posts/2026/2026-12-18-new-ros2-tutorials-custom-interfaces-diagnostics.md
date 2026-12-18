---
title: "New ROS 2 Tutorials: Custom Interfaces and Diagnostics"
description: "Write your own ROS 2 msg, srv and action files, then report the health of your robot with diagnostics, in C++ and Python, tested on Jazzy and Lyrical."
excerpt: "Define your own ROS 2 messages, services and actions, then let every node report its health, with working code in C++ and Python."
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
---

In the [last news post](/posts/new-ros2-tutorials-publisher-subscriber-services-actions/) I promised that custom interfaces would come next in the [ROS 2 series](/tutorials/ros2/). They are online, and a second tutorial came with them: ROS 2 diagnostics, the standard way for every node to tell you how it's doing.

Both tutorials continue the **CPU monitoring** example of the previous ones, with working code in **C++** and **Python**. I built and ran all the code on **Jazzy** and **Lyrical**, and the terminal output in the tutorials is real.

## ROS 2 Custom Messages, Services and Actions

[**ROS 2 Custom Messages, Services and Actions**](/tutorials/ros2/ros2-custom-interfaces/) shows how to write your own `.msg`, `.srv` and `.action` files, and when not to: the first step is always to look for a standard type that already does the job.

The example is a `CpuStatus` message, with a timestamp, the load of each core, the temperature and a severity level, published by a C++ node and read by a Python one. A `SetCpuLimits` service changes the temperature thresholds at run time. Along the way, the tutorial covers every building block of an interface: all the built-in types, fixed-size, unbounded and bounded arrays, default values, constants, and the `std_msgs/Header` that every message with a measurement should carry.

Two things surprised me while testing:

- **Nothing checks the values by default.** A number out of range silently wraps in C++, and Python accepts most wrong values too, unless you enable its checks with `ROS_PYTHON_CHECK_FIELDS=1`.
- **Two different definitions of the same type can talk to each other.** On Jazzy and Lyrical with Fast DDS, a subscriber built from an older definition keeps receiving messages without any warning, and reads the bytes with the wrong layout. Only the type hashes shown by `ros2 topic info -v` reveal the problem.

An optional advanced section, with an animated diagram, follows a definition through the build: from the `.msg` file to the generated C, C++ and Python code, and to the bytes that travel on the network.

## ROS 2 Diagnostics: Monitor the Health of Your Robot

When something goes wrong on a robot, the first question is always *which part is not working?* [**ROS 2 Diagnostics: Monitor the Health of Your Robot**](/tutorials/ros2/ros2-diagnostics/) answers it with the standard diagnostics system: every node reports its health on `/diagnostics`, with a level (OK, WARN or ERROR), a message and a list of values.

The tutorial adds diagnostics to the C++ node of the custom interfaces tutorial with `diagnostic_updater`, including a check of the rate and the timestamps of its topic, and writes a small disk space monitor in Python. Then `diagnostic_aggregator` groups all the reports into a tree, and `rqt_robot_monitor` and Foxglove show the health of the whole robot at a glance.

The most useful feature is the **STALE** level: when a node crashes or hangs, its diagnostics stop arriving, and the aggregator turns that silence into a visible status. The tutorial shows exactly how a STALE item changes the level of its group and of the whole robot, with a couple of rules that are easy to get wrong when you write a supervisor node.

## Test yourself

Both tutorials end with a quiz, so you can check what you learned before moving on.

## What's next

The next topic of the series is executors and callback groups: the diagnostics tutorial already shows why a slow callback can delay all the others of its node. Found a problem that the troubleshooting sections don't cover? [Write to me](/contact/), and I'll add it.

Happy robotics programming! 🤖
