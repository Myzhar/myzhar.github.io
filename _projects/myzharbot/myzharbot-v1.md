---
title: "MyzharBot v1: My First Tracked Robot, Built in 2012"
last_modified_at: 2026-12-04 16:03:37 +01:00
description: "MyzharBot v1, my first tracked robot (2012): STM32 motor driver over Modbus, 4S LiPo, Qt control app with a virtual joypad, and why I later needed ROS."
excerpt: "The first version of MyzharBot"
author: "Walter Lucetti"
date: 2012-01-01 12:00:00 +01:00
index: 100
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/projects/myzharbot/v1/MyzharBot-v1.0.jpg
  teaser: /assets/images/projects/myzharbot/v1/MyzharBot-v1.0.jpg
layout: single
classes: single
categories:
  - "Projects"
tags:
  - "Electronics"
  - "Mobile Robots"
---

## MyzharBot v1

The first version of MyzharBot was built in 2012, using a simple chassis made of laser-cut plastic sheets joined together with nuts and bolts.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v1/MyzharBot-v1.0.jpg" alt="MyzharBot v1, a tracked robot with a laser-cut plastic chassis" caption="MyzharBot v1" %}

## How it started

I started working on MyzharBot after leaving the "E. Piaggio" Research Center of the University of Pisa, where I had worked for six months as a researcher after my degree thesis. My job then took me to other fields, and MyzharBot became my way to keep working on robotics and artificial intelligence: a tracked platform able to perform any task that came to my mind, with a strong focus on computer vision.

## Why a tracked robot

I wanted a robot that could run on every type of floor, and tracks looked like the answer. To be honest, I can't explain why tracks have always attracted me so much. They are my joy and my pain: I'm not a mechanical engineer, and making tracks work reliably is really hard. Tension, alignment, slipping on turns... every version of MyzharBot taught me something new about them. But when everything finally works as expected, the satisfaction is huge.

## Mechanics in numbers

| MyzharBot v1 | |
| --- | --- |
| Size | about 40 × 40 cm |
| Weight | 4 to 5 kg |
| Battery | 4S LiPo |
| Motors | [Micromotors e192-12-18](https://www.micromotors.eu/motoriduttori/serie-e192/) gearmotors |
| Encoders | [AMT102-V](https://www.sameskydevices.com/product/motion-and-control/rotary-encoders/incremental/modular/amt102-v) quadrature encoders on the motor shafts |

The tracks were driven by the same Micromotors gearmotors that I still use today, and the speed and position feedback came from the same AMT102-V encoders used in the latest versions of MyzharBot.

Brushed motors are electrically noisy: every start, stop and change of direction sends spikes back into the power line. To protect the electronics I designed my own power filter, which I nicknamed the **"Mickey-Mouse" filter**.

## Electronics

The electronics were simple: they could only control the movement of the robot, with no automation capabilities.

The heart of the robot was a custom motor driver board based on an **STM32 microcontroller**, designed by my friend Mauro Soligo. The robot was controlled with simple serial commands using the **Modbus** protocol: Mauro chose it for the board, and it turned out to be a robust and well-documented way to read and write the motor registers.

## Software

To control the robot I wrote a **Qt-based control application**. It showed the odometry computed from the encoders and a few telemetry values, and it had a virtual joypad to drive the robot from a touch screen.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v1/qt-control-gui-tablet.jpg" alt="The Qt control application running on a touch screen, connected to MyzharBot v1 with a USB cable" caption="The Qt control application with its virtual joypad, connected to the robot over a serial link (frame from the GUI test video)" %}

## What went wrong

The hardware worked, but the software quickly became the real problem. Every piece had to be written from scratch: the communication with the ground control station, the video streaming, the motor controller interface... Each new feature meant writing and debugging another layer of infrastructure before I could even start working on the robot behaviour.

ROS already existed at that time, and I had heard about it, but I wrongly thought that building everything myself would be easier and faster. I was a young and naive engineer...

## Lessons for MyzharBot v2

At the end of this first version I knew that something was missing in my approach, but I didn't know its name yet. It was **ROS**, and it took me another version of the robot to understand it. The story continues with [MyzharBot v2](/projects/myzharbot/myzharbot-v2/).

## Videos

A few videos of my first tests in 2012.

**The first motor tests**: just power and mechanical feedback.

{% include video id="o4W0ir7bfkw" provider="youtube" %}

**On-place rotation**: a mechanical test to verify that the robot could turn on the spot.

{% include video id="x7R6s1xjjNg" provider="youtube" %}

**Testing the control GUI**: direct serial communication between the Qt application and the motor driver.

{% include video id="czmqUQI7SEg" provider="youtube" %}

**A rudimentary climbing test**: checking the power of the motors.

{% include video id="XWvtm3Ovpjg" provider="youtube" %}
