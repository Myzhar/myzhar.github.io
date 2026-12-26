---
title: "Electronics Tutorials"
menu_title: "Electronics"
last_modified_at: 2026-12-19 00:38:59 +01:00
description: "Hands-on electronics tutorials: wire sensors to NVIDIA Jetson and STM32 boards over SPI, I2C and UART, filter noisy data and bring it into ROS."
excerpt: "Hands-on electronics tutorials covering embedded systems, sensors, and hardware integration with NVIDIA Jetson and other platforms."
author: "Walter Lucetti"
index: 2000
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/tutorials/electronics-tutorials-banner.svg
  overlay_flip: true
  teaser: /assets/images/tutorials/electronics-tutorials-banner.svg
  og_image: /assets/images/tutorials/electronics-tutorials-banner-og.png
  og_image_alt: "ELECTRONICS TUTORIALS title in orange on a dark background framed by faint circuit traces, resistors and capacitors"
layout: single
classes: wide
toc: false
---

Welcome to the **Electronics Tutorials** series! This collection focuses on the practical side of hardware integration: wiring up sensors, talking to them over the interfaces embedded systems actually expose (SPI, I2C, UART, GPIO), and getting the data into a form your software stack can use. The tutorials cover both NVIDIA® Jetson™ platforms, which sit at the intersection of embedded hardware and the camera and sensor work covered in the rest of this site, and STM32 microcontrollers, which do the low-level work close to the sensors; the underlying concepts apply to any single-board computer or microcontroller.

## Who this series is for

These tutorials are written for developers and makers who are comfortable with a breadboard and a terminal but want a guided path through a specific sensor integration, rather than generic interface documentation. No prior experience with the specific sensor covered is assumed, but basic familiarity with Linux, the command line, and reading a datasheet will make the material easier to follow.

## A structured learning path

**1. Sensor interfacing.** [Using a FLIR Lepton3 Thermal Camera with NVIDIA Jetson](/tutorials/electronics/flir-lepton-on-jetson/) is a complete, step-by-step walkthrough of wiring a FLIR® Lepton3 thermal sensor to a Jetson board over SPI and I2C, covering the breakout board, the Jetson pinout, and the driver setup needed to pull frames off the sensor and into your own code.

**2. Microcontrollers and custom boards.** [Ultrasonic Bumper Board](/tutorials/electronics/ultrasonic-bumper-board/) moves the sensor work onto an STM32 microcontroller: four HC-SR04 ultrasonic sensors driven by an ST Nucleo32 board, firmware built on timers in One Pulse and Input Capture mode, a USART binary protocol, and a ROS driver. It is the safety bumper of MyzharBot, the layer that sees the mirrors, glass doors and glass walls that cameras and lidars miss.

**3. Processing the data.** Raw sensor readings are noisy. [Exponential Weighted Average: a Better Moving Window Average](/tutorials/electronics/exponential-weighted-average/) shows how to smooth them with a single state variable instead of a circular buffer: the derivation from the incremental mean, the equivalent window length, the start-up bias and its correction, and tested C++ and integer-only C code ready for a microcontroller.

**4. What's next.** This series is intentionally narrow today but will grow as new sensors and boards are integrated on the bench; each new tutorial follows the same format: schematic, wiring, driver setup, and a working example you can build on. Bookmark this page and check back for additions.

## Technical prerequisites

Tutorials in this series assume basic soldering and breadboarding skills, a multimeter for sanity-checking wiring before powering anything on, and, depending on the tutorial, a Linux-based single-board computer (NVIDIA Jetson) with a fresh OS image flashed and network access configured, or an STM32 board with its free development tools. Where a vendor SDK or kernel driver is required, the tutorial walks through installing it rather than assuming it is already present. Some comfort with C++ or Python is useful for adapting the example code to your own project, though each tutorial's example code runs as-is on the hardware it targets.

## Why this series exists

Sensor datasheets and vendor SDKs tell you what a chip can do, but rarely how to get from an unopened breakout board to working data on a specific single-board computer, and that gap is usually where hours disappear into pinout mismatches, missing kernel modules, and undocumented power sequencing quirks. Each tutorial here closes that gap for one specific sensor and board combination, with wiring diagrams, exact commands, and the failure modes to watch for called out explicitly.

<!-- markdownlint-disable MD055 MD056 -->

| | Tutorial | Description |
| :----: | :------: | :---------- |
| [![Using a FLIR Lepton3 Thermal Camera with NVIDIA Jetson](/assets/images/tutorials/flir_jetson/breadboard.jpg)](/tutorials/electronics/flir-lepton-on-jetson/) | [**Using a FLIR Lepton3 Thermal Camera with NVIDIA® Jetson**](/tutorials/electronics/flir-lepton-on-jetson/) | A comprehensive step-by-step guide to interfacing a FLIR® Lepton3 thermal camera with NVIDIA® Jetson™ platforms. |
| [![Ultrasonic Bumper Board](/assets/images/projects/myzharbot/v4/ultrasonic-board-prototype.jpg)](/tutorials/electronics/ultrasonic-bumper-board/) | [**Ultrasonic Bumper Board**](/tutorials/electronics/ultrasonic-bumper-board/) | Four HC-SR04 ultrasonic sensors driven by an ST Nucleo32 (STM32F303K8) board, with a USART binary protocol and a ROS driver: the safety bumper of MyzharBot. |
| [![Exponential Weighted Average: a Better Moving Window Average](/assets/images/tutorials/exponential_weighted_average/ewa-header.jpg)](/tutorials/electronics/exponential-weighted-average/) | [**Exponential Weighted Average: a Better Moving Window Average**](/tutorials/electronics/exponential-weighted-average/) | Smooth noisy sensor data with one state variable instead of a circular buffer: derivation, equivalent window length, start-up bias correction, and C/C++ code for microcontrollers, including a fixed-point version. |
{: style="table-layout: fixed;" }

<!-- markdownlint-enable MD055 MD056 -->

<style>
  table th:nth-child(1), table td:nth-child(1) { width: 20%; }
  table th:nth-child(2), table td:nth-child(2) { width: 25%; }
  table th:nth-child(3), table td:nth-child(3) { width: 55%; }
</style>
