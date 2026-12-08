---
title: "SmarTC: Smart Thermal Camera"
last_modified_at: 2026-12-04 19:59:46 +01:00
description: "SmarTC, the smart thermal camera built with a FLIR Lepton3 and a BeagleBone Blue that won the 2017 FLIR Lepton 3 and BeagleBone Blue challenge."
excerpt: "A FLIR® Lepton3 thermal sensor and a BeagleBone Blue turned into a smart sensor for robots: the winner of the 2017 Lepton 3/BeagleBone Blue challenge."
author: "Walter Lucetti"
date: 2017-10-12 10:10:11 +02:00
index: 4000
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/projects/smartc/lepton3-in-3d-printed-case.jpg
  teaser: /assets/images/projects/smartc/lepton3-in-3d-printed-case.jpg
  og_image_alt: "Small white 3D printed case with a round lens opening, mounted on a green perforated circuit board"
  actions:
    - label: "<i class='fab fa-github'></i> GitHub Repository"
      url: "https://github.com/Myzhar/Lepton3_BBB"
      target: _blank
layout: single
classes: single

gallery_start:
  - url: /assets/images/projects/smartc/beaglebone-blue-and-lepton3-arrived.jpg
    image_path: /assets/images/projects/smartc/beaglebone-blue-and-lepton3-arrived.jpg
    alt: "A BeagleBone Blue on its box, next to the FLIR Lepton3 sensor and its breakout board"
    title: "The BeagleBone Blue and the Lepton3 just arrived, 3 August 2017"
  - url: /assets/images/projects/smartc/lepton3-first-wiring.jpg
    image_path: /assets/images/projects/smartc/lepton3-first-wiring.jpg
    alt: "The Lepton3 breakout board wired to the BeagleBone Blue with jumper wires"
    title: "The first wiring, 12 August 2017"
  - url: /assets/images/projects/smartc/lepton3-wired-beaglebone-blue.jpg
    image_path: /assets/images/projects/smartc/lepton3-wired-beaglebone-blue.jpg
    alt: "The BeagleBone Blue powered on, with the Lepton3 breakout connected"
    title: "Talking to the sensor, 25 August 2017"
  - url: /assets/images/projects/smartc/lepton3-breakout-green-support.jpg
    image_path: /assets/images/projects/smartc/lepton3-breakout-green-support.jpg
    alt: "The Lepton3 breakout board and its wiring mounted on a green support"
    title: "The breakout on its support, 26 August 2017"
gallery_final:
  - url: /assets/images/projects/smartc/smartc-assembled-front.jpg
    image_path: /assets/images/projects/smartc/smartc-assembled-front.jpg
    alt: "SmarTC assembled: the Lepton3 in its white case on top of the BeagleBone Blue in a green case"
    title: "SmarTC assembled, 17 October 2017"
  - url: /assets/images/projects/smartc/smartc-assembled-side.jpg
    image_path: /assets/images/projects/smartc/smartc-assembled-side.jpg
    alt: "SmarTC assembled, seen from the side, on the BeagleBone Blue box"
    title: "From the side"
  - url: /assets/images/projects/smartc/smartc-on-beaglebone-box.jpg
    image_path: /assets/images/projects/smartc/smartc-on-beaglebone-box.jpg
    alt: "SmarTC from above, resting on the BeagleBone Blue box"
    title: "From above"
  - url: /assets/images/projects/smartc/smartc-finished-walter.jpg
    image_path: /assets/images/projects/smartc/smartc-finished-walter.jpg
    alt: "Me holding the finished SmarTC"
    title: "The finished SmarTC and me"
gallery_case:
  - url: /assets/images/projects/smartc/lepton3-breakout-and-case-parts.jpg
    image_path: /assets/images/projects/smartc/lepton3-breakout-and-case-parts.jpg
    alt: "FLIR Lepton3 breakout board next to the two halves of its 3D printed case"
    title: "The Lepton3 breakout board and the two parts of the 3D printed case"
  - url: /assets/images/projects/smartc/lepton3-case-printed-parts.jpg
    image_path: /assets/images/projects/smartc/lepton3-case-printed-parts.jpg
    alt: "The two white 3D printed parts of the Lepton3 case seen from the inside"
    title: "The printed parts of the case, inside view"
  - url: /assets/images/projects/smartc/lepton3-case-back-cover.jpg
    image_path: /assets/images/projects/smartc/lepton3-case-back-cover.jpg
    alt: "Back cover of the Lepton3 case with diagonal ventilation slots"
    title: "The back cover, with ventilation slots"
  - url: /assets/images/projects/smartc/lepton3-breakout-in-open-case.jpg
    image_path: /assets/images/projects/smartc/lepton3-breakout-in-open-case.jpg
    alt: "Lepton3 breakout board seated in the front half of the case, with the back cover beside it"
    title: "The breakout board seated in the case"
  - url: /assets/images/projects/smartc/lepton3-in-3d-printed-case.jpg
    image_path: /assets/images/projects/smartc/lepton3-in-3d-printed-case.jpg
    alt: "The closed 3D printed case with the Lepton3 lens visible, mounted on a perfboard"
    title: "The Lepton3 in its closed case"

categories:
  - "Projects"
tags:
  - "Thermal Imaging"
  - "Computer Vision"
  - "Electronics"
  - "3D Printing"
  - "Mobile Robots"
---

## How it started

It was May 2017 when I bumped into a web page about a challenge organized by [FLIR®](https://www.flir.com/){:target="_blank"} and the [BeagleBoard.org Foundation](https://www.beagleboard.org/){:target="_blank"}: the [BeagleBone Blue challenge with FLIR Lepton](https://www.beagleboard.org/blog/2017-06-27-beaglebone-blue-challenge-with-flir-lepton){:target="_blank"}. I know FLIR cameras very well, and I had a clear idea of how useful they could be for robotic applications. Pairing a [FLIR® Lepton3](https://oem.flir.com/products/lepton/){:target="_blank"} thermal sensor with the [BeagleBone Blue](https://www.beagleboard.org/boards/beaglebone-blue){:target="_blank"} single board computer was the right starting point to put that idea into practice, and so the project **SmarTC, Smart Thermal Camera**, was born.

## The idea

As a computer engineer specialized in robotics, computer vision and artificial intelligence, I wanted to use the FLIR Lepton3 LWIR (Long Wave Infrared) camera to create an intelligent sensor, capable of better understanding the environment where a robot operates:

- with an LWIR sensor, the robot can better distinguish the obstacles around it and separate *animated* (hot) objects from *inanimate* (cold) ones, reacting to their movements according to their classification;
- the same sensor can detect humans and animals, making robots safer;
- a thermal sensor does not need visible light, so the robot can keep working safely in the dark, at night or during an electrical fault.

The combination of the Lepton3 sensor and the computational power of the BeagleBone Blue could result in a *smart thermal camera* useful for autonomous domestic robots or autonomous flying drones.

## From finalist to winner

I submitted my idea and crossed my fingers. On August 1st, 2017, I received an email from the judging panel telling me that I was one of the five finalists. A few days later a Lepton3 thermal camera and a BeagleBone Blue arrived, and the real work started.

{% include gallery id="gallery_start" caption="The first weeks with the Lepton3 and the BeagleBone Blue, August 2017" %}

It was not easy to get started with the Lepton3. I ran into a lot of trouble writing stable C/C++ code to acquire thermal images on the BeagleBone Blue, but with the help of previous work done on the former Lepton sensors, and a lot of patience from Jason Kridner (the father of the Beagle board family), I finally reached my goal: a thermal video stream in my hands.

In the end SmarTC won the challenge: FLIR announced it in the news post [Lepton 3/BeagleBone Blue contest winner](https://lepton.flir.com/news-and-updates/lepton-3-beaglebone-blue-contest-winner/){:target="_blank"}, and the project is also listed on the [BeagleBoard.org projects page](https://www.beagleboard.org/projects/smartc-smart-thermal-camera){:target="_blank"}. The full write-up I submitted is on [Hackster.io](https://www.hackster.io/Myzhar/smartc-smart-thermal-camera-477acb){:target="_blank"}.

## Talking to the Lepton3

The Lepton3 interface is made of two buses:

- **SPI**, used to continuously stream the thermal frames;
- **I2C**, used to send control commands and to read the status of the sensor.

Everything is described in two FLIR documents, the *Lepton 3 Long Wave Infrared (LWIR) Datasheet* and the *Lepton Software Interface Description Document (IDD)*. Understanding both in detail is necessary to deal with the Lepton3... and I understood this statement only after ten days of panic.

{% include figure popup=true image_path="/assets/images/projects/smartc/lepton3-beaglebone-blue-spi-i2c-test.jpg" alt="The Lepton3 in its white 3D printed case on a perfboard, wired to a BeagleBone Blue in a green case, with an oscilloscope probe clipped to the bus" caption="SPI and I2C test: the Lepton3 wired to the BeagleBone Blue, with the oscilloscope probe on the bus" %}

## The 3D printed case

To protect the sensor and mount it on a robot, I designed a small 3D printed case for the Lepton3 breakout board: a front half that holds the board with an opening for the lens, and a back cover with ventilation slots. The model is free to download on [MakerWorld](https://makerworld.com/en/models/44186-flir-lepton3-breakout-case){:target="_blank"}.

{% include gallery id="gallery_case" caption="The 3D printed case I designed for the FLIR Lepton3 breakout board." %}

In October 2017 SmarTC was complete: the Lepton3 in its case, mounted on the BeagleBone Blue.

{% include gallery id="gallery_final" caption="SmarTC complete, October 2017" %}

## The work, step by step

These videos show the progress of the project, step by step.

### FLIR Lepton3 on BeagleBone Blue #1

{% include video id="x8RtKqNIoiE" provider="youtube" %}

### FLIR Lepton3 on BeagleBone Blue #2

{% include video id="Yov98Ps2ttc" provider="youtube" %}

### FLIR Lepton3 on BeagleBone Blue #3

{% include video id="WnkK0AOtyL8" provider="youtube" %}

### FLIR Lepton3 on BeagleBone Blue #4 [RGB]

{% include video id="q9jo-DKUZwI" provider="youtube" %}

### FLIR Lepton3 on BeagleBone Blue #5 [RGB + GStreamer + WiFi]

{% include video id="M3fWsL04igE" provider="youtube" %}

### The final video

The final video presents the basis of the algorithm I wanted to apply to robotics:

{% include video id="SreAGYvtbhI" provider="youtube" %}

## Source code

The source code I wrote for the challenge is publicly available on GitHub: [Myzhar/Lepton3_BBB](https://github.com/Myzhar/Lepton3_BBB){:target="_blank"}, a grabber for the BeagleBone Blue that acquires thermal images from the Lepton3 sensor.

## What came next

When the challenge ended, my plan was to bring everything I had learned into the [MyzharBot project](/projects/myzharbot/), giving the robot the ability to see temperature and to navigate in the dark, and to exploit more of the BeagleBone Blue, mainly its 9-axis IMU and its motor control capabilities.

The Lepton3 came back a few years later on a different platform: in 2020 I connected the same sensor to an NVIDIA® Jetson™ Nano. That work is now the tutorial [Using a FLIR Lepton3 Thermal Camera with NVIDIA® Jetson](/tutorials/electronics/flir-lepton-on-jetson/).
