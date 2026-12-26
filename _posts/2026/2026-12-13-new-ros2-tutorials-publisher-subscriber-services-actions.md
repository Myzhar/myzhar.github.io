---
title: "New ROS 2 Tutorials: Topics, Services and Actions"
description: "Write your first ROS 2 publisher and subscriber, then learn services vs actions with a CPU stress test, in C++ and Python, tested on Jazzy and Lyrical."
excerpt: "Your first ROS 2 publisher and subscriber, then when a node should use a topic, a service or an action, with working code in C++ and Python."
date: 2026-12-13 12:00:00 +01:00
author: "Walter Lucetti"
layout: single
classes: wide
toc: false
breadcrumbs: false

sitemap: true
noindex: false

header:
  teaser: /assets/images/ros2/ros2-services-actions.jpg
  og_image_alt: "ROS 2 logo above the title ROS 2 Services and Actions in C++ and Python in glowing purple, with request, response, goal, feedback and result"
  overlay_image: /assets/images/ros2/ros2-services-actions.jpg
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
  - "Topics, Services & Actions"
---

In the [last news post](/posts/new-ros2-tutorials-workspaces-multiple-machines/) I promised that the next tutorials of the [ROS 2 series](/tutorials/ros2/) would be your first publisher and subscriber, and then services and actions. Both are now online, the result of my evenings and weekend over the last week. With them, the series finally covers the three ways ROS 2 nodes talk to each other, each one with working code in **C++** and **Python**.

Both examples do something you can use on a real robot: they work with the **CPU temperature** of your computer. I built and ran all the code on **Jazzy** and **Lyrical**, and it passes the default linters on both.

## ROS 2 Publisher and Subscriber

[**ROS 2 Publisher and Subscriber in C++ and Python**](/tutorials/ros2/ros2-publisher-subscriber/) is the hello world of ROS 2, and it was strangely missing from the series. One node publishes the CPU temperature, the other prints a warning above a threshold. You write both nodes with `rclcpp` and with `rclpy`, and register them in `CMakeLists.txt`, `setup.py` and `package.xml`. Then a C++ publisher talks to a Python subscriber, with no change to either node.

Two sections go beyond the usual hello world:

- **Publishing only when someone is listening.** `get_subscription_count()` lets a publisher skip its work when nobody subscribes to its topic, which matters for nodes that run AI inference or process camera images.
- **"My subscriber receives nothing."** The usual suspects, from a typo in the topic name to incompatible QoS settings, plus a classic C++ trap: a subscription that silently disappears because it was never stored in the class.

## ROS 2 Services and Actions

[**ROS 2 Services and Actions in C++ and Python**](/tutorials/ros2/ros2-services-actions/) answers a question I see in almost every ROS 2 design review: *should this be a topic, a service or an action?* A wrong choice often works at first and hurts later, so the tutorial compares the three patterns side by side, then gives you a simple three-step rule to decide and two anti-patterns to avoid.

The example is a real tool: a **CPU stress test** for the computer of your robot. The server offers a service to check the temperature sensor, and an action that loads every CPU core, streams the temperature as feedback, and stops whenever the client asks. Our client asks by itself as soon as the temperature crosses a limit. Run it with the robot closed in its real enclosure, and you'll know whether its computer overheats under full load. Watch the CPU frequency at the same time, and you'll also see whether it slows down to protect itself.

Two animated diagrams show how messages travel between client and server, and how an action is built on three services and two topics that ROS 2 keeps out of sight.

Five behaviors that can cost you an afternoon of debugging, all explained in the troubleshooting section:

- A service client with the wrong type gets no error: it never sees the server, and `ros2 service call` waits for it forever.
- Waiting for a service response inside a callback blocks the node: in Python, `call()` hangs until its timeout, or forever, and in C++, `spin_until_future_complete()` throws an exception.
- With the default single-threaded executor, a Python action server can't answer anything until the running goal ends, not even the request to cancel it.
- Pressing `Ctrl+C` on our client doesn't stop the goal on the server, while `ros2 action send_goal` cancels it before exiting.
- Some behaviors differ between Jazzy and Lyrical, from the timeout of a blocking service call in Python to what happens when you stop a C++ server in the middle of a goal.

## Test yourself

Both tutorials include a quiz at the end, so you can check what you learned before moving on.

## What's next

Custom interfaces come next: the stress test only scratches the surface with a minimal `.action` file. After them come executors and callback groups, which deserve a tutorial of their own. Found a behavior that the troubleshooting sections don't cover? [Write to me](/contact/), and I'll add it.

Happy robotics programming! 🤖
