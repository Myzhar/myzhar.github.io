---
title: "New ROS 2 Tutorials: Topics, Services and Actions"
description: "Two new tutorials join my ROS 2 series: your first publisher and subscriber, and services and actions, in C++ and Python, tested on Jazzy and Lyrical."
excerpt: "Write your first ROS 2 nodes, then learn when a node should use a topic, a service or an action: two new tutorials for the series, in C++ and Python."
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

In the [last news post](/posts/new-ros2-tutorials-workspaces-multiple-machines/) I promised that the next tutorials of the [ROS 2 series](/tutorials/ros2/) would be your first publisher and subscriber, and then services and actions. Both are now online. With them, the series finally covers the three ways ROS 2 nodes talk to each other, with working code in **C++** and **Python** for each one.

As always, I didn't want examples that you throw away after reading. The two tutorials share the same theme, the **CPU temperature** of your computer, and every line of code was built, run and checked with the default linters on **Jazzy** and **Lyrical**.

## ROS 2 Publisher and Subscriber

[**ROS 2 Publisher and Subscriber in C++ and Python**](/tutorials/ros2/ros2-publisher-subscriber/) is the hello world of ROS 2, and it was strangely missing from the series. The publisher reads the CPU temperature twice per second and sends it on a topic; the subscriber warns you when the CPU gets too hot. You write both nodes twice, with `rclcpp` and with `rclpy`, register them in `CMakeLists.txt`, `setup.py` and `package.xml`, and then make a C++ publisher talk to a Python subscriber without changing a line.

Two sections go beyond the usual hello world:

- **Publishing only when someone is listening.** With `get_subscription_count()`, a publisher can skip its work when nobody subscribes to its topic. For a temperature it saves almost nothing, but for a node that runs AI inference or processes camera images, it saves CPU, GPU and energy.
- **"My subscriber receives nothing."** The most common reasons, from a typo in the topic name to incompatible QoS settings, and the classic C++ mistake of a subscription stored in a local variable, destroyed at the end of the constructor without any error.

## ROS 2 Services and Actions

[**ROS 2 Services and Actions in C++ and Python**](/tutorials/ros2/ros2-services-actions/) answers a question I see in almost every ROS 2 design review: *should this be a topic, a service or an action?* They look similar, and choosing the wrong one is one of the most common design mistakes in ROS 2 systems. The tutorial starts with the difference between the three patterns, three simple questions to pick the right one, and two anti-patterns to avoid.

Then it builds a real tool: a **CPU stress test** for the computer of your robot. The server offers a service to check the temperature sensor, and an action that keeps all the CPU cores busy, reports the temperature as feedback, and can be canceled at any moment. The client cancels the test by itself when the CPU gets too hot. It's how you find out whether the computer of your robot, closed in its real enclosure, can run your software at full load without slowing down.

Two animated diagrams show the messages travelling between client and server, and how an action is built on three hidden services and two hidden topics.

Testing every scenario on both distributions gave me a few surprises, which ended up in the troubleshooting section:

- A service client with the wrong type gets no error: it simply waits forever.
- Waiting for a service response inside a callback freezes a Python node, and throws an exception in C++.
- With the default executor, a Python action server can't receive the cancel request of the goal it is running.
- Pressing `Ctrl+C` on the client doesn't stop the goal on the server.
- Some behaviors changed between Jazzy and Lyrical, from the timeout of a blocking service call in Python to what happens when you stop a C++ server in the middle of a goal.

Both tutorials end with a quiz, so you can check what you learned.

## What's next

Next on my list are custom interfaces, which the stress test only touches with a minimal `.action` file, and executors and callback groups, which deserve a tutorial of their own. If something in the new tutorials doesn't work on your machine, [let me know](/contact/) and I'll add it to the troubleshooting sections.

Happy robotics programming! 🤖
