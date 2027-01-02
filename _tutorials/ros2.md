---
title: "ROS 2 Tutorials for Robotics Developers"
menu_title: "ROS 2"
last_modified_at: 2026-12-19 00:38:59 +01:00
description: "ROS 2 tutorials from installation to multi-machine setups: nodes, topics, services, actions, parameters, launch files, executors, QoS and lifecycle nodes."
excerpt: "Structured ROS 2 tutorials for all levels: nodes, colcon workspaces, topics, services, actions, parameters, launch files, QoS and multi-machine setups."
author: "Walter Lucetti"
redirect_from:
  - /tutorials/ros2/ros2-tutorials/
  - /ros2/
index: 1000
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/tutorials/ros2-tutorials-banner.svg
  overlay_flip: true
  teaser: /assets/images/tutorials/ros2-tutorials-banner.svg
  og_image: /assets/images/tutorials/ros2-tutorials-banner-og.png
  og_image_alt: "ROS 2 TUTORIALS title in blue on a dark background with network node graphs on both sides"
  actions:
    - label: "<i class='fas fa-globe'></i> Official ROS 2 Website"
      url: "https://www.ros.org/"
      target: _blank
layout: single
classes: wide
toc: false
sitemap: true
noindex: false
---

Welcome to the **ROS 2 Tutorials** series! ROS 2 (Robot Operating System 2) is the open-source framework that powers most modern robotics projects, from research prototypes to industrial and commercial platforms. This collection is designed to take you from your very first `ros2 run` command all the way to production-grade concepts like lifecycle management and Quality of Service tuning, with each tutorial written to be practical, self-contained, and easy to follow.

## Who this series is for

Whether you're a student building your first robot, a hobbyist experimenting with ROS 2 on a Raspberry Pi, or a professional engineer integrating ROS 2 into a commercial product, you'll find tutorials pitched at your level. No prior ROS 2 experience is assumed; each article introduces the concepts it needs before putting them to work. Some familiarity with Linux (Ubuntu is the reference platform for most examples) and basic command-line usage is helpful, and a working knowledge of Python or C++ will make the code samples easier to follow, but neither is a hard requirement to get started.

## A structured learning path

Rather than a random collection of how-tos, this series is organized as a progression, so you can follow it from top to bottom or jump straight to the topic you need.

**1. Getting started.** Begin with [Understanding ROS 2](/tutorials/ros2/understanding-ros2/) for the history and core concepts behind the framework, then move to [Install ROS 2 on Ubuntu: Jazzy, Lyrical and Humble](/tutorials/ros2/installing-ros2/) to set up your development environment. From there, [Starting ROS 2 Nodes](/tutorials/ros2/starting-ros2-nodes/) walks you through running your first nodes with `ros2 run` and `ros2 launch`. [ROS 2 Workspaces, Packages and colcon Explained](/tutorials/ros2/ros2-workspaces-packages-colcon/) then opens the box: how workspaces stack as underlay and overlay, how to create and build your own packages, and how to fix the "Package not found" error. With the packages in place, [ROS 2 Publisher and Subscriber in C++ and Python](/tutorials/ros2/ros2-publisher-subscriber/) turns them into real nodes that exchange messages on a topic.

**2. Core building blocks.** Once your environment is running, the next group of tutorials covers the concepts every ROS 2 developer eventually needs. [ROS 2 Middleware Explained: DDS, Zenoh and RMW](/tutorials/ros2/understanding-ros2-middleware/) explains how nodes actually talk to each other under the hood, comparing DDS implementations with Zenoh. [ROS 2 Parameters: YAML Files and Dynamic Reconfigure](/tutorials/ros2/configure-node-with-parameters/) shows how to make your nodes configurable at runtime instead of hardcoding values, and [ROS 2 Namespaces and Node Names Explained](/tutorials/ros2/understanding-ros2-namespace-node-name/) explains how to structure larger systems without naming collisions. [ROS 2 Services and Actions in C++ and Python](/tutorials/ros2/ros2-services-actions/) completes the communication patterns: when to send a request and wait for the response, when to start a long job with feedback and cancel, and how to write both. When no standard type fits your data, [ROS 2 Custom Messages, Services and Actions](/tutorials/ros2/ros2-custom-interfaces/) shows how to define your own `.msg`, `.srv` and `.action` files, from field types, arrays and constants to `std_msgs/Header`, and how to use them from C++ and Python. Finally, [ROS 2 Diagnostics: Monitor the Health of Your Robot](/tutorials/ros2/ros2-diagnostics/) shows how every node can report its health on `/diagnostics`, how the aggregator groups the reports and flags the nodes that went silent, and how to watch it all in `rqt_robot_monitor`.

**3. Advanced topics.** The final group is aimed at developers building larger, more demanding systems. [ROS 2 Python Launch Files and Launch Arguments](/tutorials/ros2/python-launch-explained/) goes deep into the syntax and structure of launch files, which quickly become essential once a project grows beyond a handful of nodes. [ROS 2 Executors and Callback Groups: Avoid Deadlocks](/tutorials/ros2/ros2-executors-callback-groups/) shows which thread runs each callback, and how to call a service from a callback without freezing the node. [ROS 2 Composable Nodes and Component Containers](/tutorials/ros2/ros2-node-composition-explained/) covers how to run multiple nodes in a single process for lower overhead and zero-copy communication. [ROS 2 Lifecycle Nodes and the Nav2 Lifecycle Manager](/tutorials/ros2/ros2-lifecycle-nodes/) explains the managed-node state machine used by tools like Nav2, and [ROS 2 QoS Profiles and Compatibility Explained](/tutorials/ros2/understanding-ros2-qos/) tackles Quality of Service policies, one of the most common sources of "why aren't my nodes talking to each other" bugs in real deployments. When your system grows beyond one computer, [ROS 2 on Multiple Machines](/tutorials/ros2/ros2-multi-machine-networking/) explains `ROS_DOMAIN_ID` and discovery, and how to make nodes talk across Wi-Fi, Docker, WSL2 and Jetson.

## What you'll need

Most tutorials assume a recent Ubuntu LTS release (22.04, 24.04 or 26.04) with a supported ROS 2 distribution installed; the [Installing ROS 2](/tutorials/ros2/installing-ros2/) tutorial covers this step by step if you haven't done it yet. A terminal, a text editor, and a willingness to run a few commands are all you really need to get value out of these guides. Code examples are provided in Python and, where relevant, C++, so pick whichever language matches your project.

## Why ROS 2, and why this series

ROS 2 was built to address the real-time, security, and multi-robot requirements that its predecessor couldn't fully satisfy, and it has since become the de facto standard for robot software development across academia and industry. Understanding it well pays off far beyond any single project: the concepts covered here (node communication, parameters, namespaces, launch files, composition, lifecycle management, and QoS) form the backbone of almost every ROS 2-based system you'll encounter, including popular stacks like Nav2 and MoveIt.

This series exists because these concepts are often scattered across official documentation, forum threads, and outdated blog posts. Each tutorial here distills a single topic into a focused, up-to-date explanation with runnable examples, so you can build a solid mental model instead of just copying commands. Bookmark this page and come back to it as your projects grow in complexity; new tutorials are added regularly as the ROS 2 ecosystem evolves.

<!-- markdownlint-disable MD055 MD056 -->

| | Tutorial | Level | Description |
| :----: | :------: | :----: | :---------- |
| [![Understanding ROS 2](/assets/images/ros2/understanding-ros2.jpg)](/tutorials/ros2/understanding-ros2/) | [**Understanding ROS 2**](/tutorials/ros2/understanding-ros2/) | Getting started | An introduction to ROS 2, including a brief history, an overview of key concepts and core components, and a look at the framework's capabilities. |
| [![Install ROS 2 on Ubuntu: Jazzy, Lyrical and Humble](/assets/images/ros2/installing-ros2.jpg)](/tutorials/ros2/installing-ros2/) | [**Install ROS 2 on Ubuntu: Jazzy, Lyrical and Humble**](/tutorials/ros2/installing-ros2/) | Getting started | A step-by-step guide to installing ROS 2 on your system, covering prerequisites and instructions for Ubuntu-based platforms. |
| [![Starting ROS 2 Nodes](/assets/images/ros2/starting-ros2-nodes.jpg)](/tutorials/ros2/starting-ros2-nodes/) | [**Starting ROS 2 Nodes**](/tutorials/ros2/starting-ros2-nodes/) | Getting started | Learn the basics of launching ROS 2 nodes using `ros2 run` and `ros2 launch`, including an example of creating a simple Python launch file. |
| [![ROS 2 Workspaces, Packages and colcon Explained](/assets/images/ros2/ros2-workspaces-packages-colcon.jpg)](/tutorials/ros2/ros2-workspaces-packages-colcon/) | [**ROS 2 Workspaces, Packages and colcon**](/tutorials/ros2/ros2-workspaces-packages-colcon/) | Getting started | Understand underlay and overlay workspaces and sourcing, create C++ and Python packages, install dependencies with `rosdep`, build with `colcon`, and fix the "Package not found" error. |
| [![ROS 2 Publisher and Subscriber in C++ and Python](/assets/images/ros2/ros2-publisher-subscriber.jpg)](/tutorials/ros2/ros2-publisher-subscriber/) | [**ROS 2 Publisher and Subscriber**](/tutorials/ros2/ros2-publisher-subscriber/) | Getting started | Write your first publisher and subscriber nodes in C++ and Python, build them with colcon, inspect topics with `ros2 topic`, and find out why a subscriber receives nothing. |
| [![ROS 2 Middleware Explained: DDS, Zenoh and RMW](/assets/images/ros2/understanding-ros2-middleware.jpg)](/tutorials/ros2/understanding-ros2-middleware/) | [**ROS 2 Middleware Explained: DDS, Zenoh and RMW**](/tutorials/ros2/understanding-ros2-middleware/) | Core building blocks | A deep dive into the ROS 2 communication middleware, covering key concepts, customization options, strengths and weaknesses of available implementations, and Zenoh as the only alternative to DDS-based solutions. |
| [![ROS 2 Parameters: YAML Files and Dynamic Reconfigure](/assets/images/ros2/configure-ros2-nodes.jpg)](/tutorials/ros2/configure-node-with-parameters/) | [**ROS 2 Parameters: YAML Files and Dynamic Reconfigure**](/tutorials/ros2/configure-node-with-parameters/) | Core building blocks | Learn how to configure ROS 2 nodes using parameters via CLI commands and YAML files, with practical examples for modifying node behavior at runtime. |
| [![ROS 2 Namespaces and Node Names Explained](/assets/images/ros2/understanding-ros2-node-names-namespaces.jpg)](/tutorials/ros2/understanding-ros2-namespace-node-name/) | [**ROS 2 Namespaces and Node Names Explained**](/tutorials/ros2/understanding-ros2-namespace-node-name/) | Core building blocks | An explanation of node names and namespaces in ROS 2, including best practices for naming and organizing nodes within a ROS 2 system. |
| [![ROS 2 Services and Actions in C++ and Python](/assets/images/ros2/ros2-services-actions.jpg)](/tutorials/ros2/ros2-services-actions/) | [**ROS 2 Services and Actions**](/tutorials/ros2/ros2-services-actions/) | Core building blocks | Topic, service or action? Learn when to use each, then write service and action servers and clients in C++ and Python, send and cancel goals from the command line, and fix a client that waits forever. |
| [![ROS 2 Custom Messages, Services and Actions](/assets/images/ros2/ros2-custom-interfaces.jpg)](/tutorials/ros2/ros2-custom-interfaces/) | [**ROS 2 Custom Messages, Services and Actions**](/tutorials/ros2/ros2-custom-interfaces/) | Core building blocks | Write your own `.msg`, `.srv` and `.action` files: every built-in field type, arrays and bounds, defaults and constants, `std_msgs/Header` and nested types, then use them from C++ and Python nodes. |
| [![ROS 2 Diagnostics: Monitor the Health of Your Robot](/assets/images/ros2/ros2-diagnostics.jpg)](/tutorials/ros2/ros2-diagnostics/) | [**ROS 2 Diagnostics**](/tutorials/ros2/ros2-diagnostics/) | Core building blocks | Report the health of your nodes on `/diagnostics` with `diagnostic_updater` in C++ and Python, check topic rates and timestamps, group everything with the aggregator, and spot STALE nodes in `rqt_robot_monitor`. |
| [![ROS 2 Python Launch Files and Launch Arguments](/assets/images/ros2/python-launch-explained.jpg)](/tutorials/ros2/python-launch-explained/) | [**ROS 2 Python Launch Files and Launch Arguments**](/tutorials/ros2/python-launch-explained/) | Advanced | Python launch file explained in detail, covering structure, syntax, and best practices. |
| [![ROS 2 Executors and Callback Groups: Avoid Deadlocks](/assets/images/ros2/ros2-executors-callback-groups.jpg)](/tutorials/ros2/ros2-executors-callback-groups/) | [**ROS 2 Executors and Callback Groups**](/tutorials/ros2/ros2-executors-callback-groups/) | Advanced | Call a service from a callback without freezing your node: single-threaded, multi-threaded and events executors, callback groups, `await` and `AsyncNode`, with the differences between Humble, Jazzy and Lyrical. |
| [![ROS 2 Composable Nodes and Component Containers](/assets/images/ros2/ros2-node-composition-explained.jpg)](/tutorials/ros2/ros2-node-composition-explained/) | [**ROS 2 Composable Nodes and Component Containers**](/tutorials/ros2/ros2-node-composition-explained/) | Advanced | Learn how to use ROS 2 node composition to run multiple nodes in a single process, reducing overhead and enabling zero-copy intra-process communication. |
| [![ROS 2 Lifecycle Nodes and the Nav2 Lifecycle Manager](/assets/images/ros2/ros2-lifecycle-nodes.jpg)](/tutorials/ros2/ros2-lifecycle-nodes/) | [**ROS 2 Lifecycle Nodes and the Nav2 Lifecycle Manager**](/tutorials/ros2/ros2-lifecycle-nodes/) | Advanced | Understand the ROS 2 lifecycle state machine from first principles: all states, all transitions, the callbacks you must implement, and how Nav2's Lifecycle Manager and real hardware drivers use it. |
| [![ROS 2 QoS Profiles and Compatibility Explained](/assets/images/ros2/understanding-ros2-qos.jpg)](/tutorials/ros2/understanding-ros2-qos/) | [**ROS 2 QoS Profiles and Compatibility Explained**](/tutorials/ros2/understanding-ros2-qos/) | Advanced | A deep dive into Quality of Service: why QoS matters, every QoS policy explained, publisher/subscriber compatibility tables, and how to tune QoS using node parameters and `qos_overrides`. |
| [![ROS 2 on Multiple Machines: ROS_DOMAIN_ID and Discovery](/assets/images/ros2/ros2-multi-machine-networking.jpg)](/tutorials/ros2/ros2-multi-machine-networking/) | [**ROS 2 on Multiple Machines**](/tutorials/ros2/ros2-multi-machine-networking/) | Advanced | Run ROS 2 across machines: `ROS_DOMAIN_ID`, DDS discovery, static peers, the Fast DDS Discovery Server and Zenoh, the firewall, and the Docker, WSL2 and Jetson traps. |
{: style="table-layout: fixed;" }

<!-- markdownlint-enable MD055 MD056 -->

<style>
  table th:nth-child(1), table td:nth-child(1) { width: 20%; }
  table th:nth-child(2), table td:nth-child(2) { width: 22%; }
  table th:nth-child(3), table td:nth-child(3) { width: 13%; }
  table th:nth-child(4), table td:nth-child(4) { width: 45%; }
</style>

**Happy robotics programming!** :robot:
