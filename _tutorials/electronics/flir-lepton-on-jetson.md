---
title: "FLIR Lepton3 Thermal Camera on NVIDIA® Jetson"
last_modified_at: 2026-12-19 00:38:59 +01:00
short_title: "FLIR Lepton 3 on Jetson"
date: 2026-01-14 20:24:23 +01:00
description: "Connect a FLIR Lepton3 thermal camera to NVIDIA Jetson: SPI and I2C wiring, Jetson-IO setup, the SPI buffer size, a C++ library and an OpenCV demo."
excerpt: "A comprehensive step-by-step guide to interfacing a FLIR® Lepton3 thermal camera with NVIDIA® Jetson™ platforms."
author: "Walter Lucetti"
index: 2010
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/tutorials/flir_jetson/breadboard.jpg
  teaser: /assets/images/tutorials/flir_jetson/breadboard.jpg
  og_image_alt: "FLIR Lepton thermal camera breakout board v1.4 with labelled pins, plugged into a perfboard with colored jumper wires"
  actions:
    - label: "<i class='fab fa-github'></i> GitHub Repository"
      url: "https://github.com/Myzhar/Lepton3_Jetson"
      target: _blank
layout: single
classes: single

gallery_fever2020:
  - url: /assets/images/tutorials/flir_jetson/zed2-lepton3-front-2020.jpg
    image_path: /assets/images/tutorials/flir_jetson/zed2-lepton3-front-2020.jpg
    alt: "Front view of the StereoLabs ZED 2 with the FLIR Lepton3 in a white printed case on top"
    title: "The Lepton3 on top of the ZED 2, September 2020"
  - url: /assets/images/tutorials/flir_jetson/lepton3-printed-case-2020.jpg
    image_path: /assets/images/tutorials/flir_jetson/lepton3-printed-case-2020.jpg
    alt: "Close view of the FLIR Lepton3 inside its white 3D printed case on the carrier board"
    title: "The Lepton3 in its 3D printed case"
  - url: /assets/images/tutorials/flir_jetson/fever-control-prototype-2020.jpg
    image_path: /assets/images/tutorials/flir_jetson/fever-control-prototype-2020.jpg
    alt: "The ZED 2 and the Lepton3 on a tripod, next to the Jetson board on a yellow printed base"
    title: "The whole prototype on my desk"
gallery_pcb:
  - url: /assets/images/tutorials/flir_jetson/breadboard.jpg
    image_path: /assets/images/tutorials/flir_jetson/breadboard.jpg
    alt: "Front View of the Breadboard"
    title: "Front View of the Breadboard"
  - url: /assets/images/tutorials/flir_jetson/breadboard_top.jpg
    image_path: /assets/images/tutorials/flir_jetson/breadboard_top.jpg
    alt: "Top View of the Breadboard"
    title: "Top View of the Breadboard"
  - url: /assets/images/tutorials/flir_jetson/breadboard_bottom.jpg
    image_path: /assets/images/tutorials/flir_jetson/breadboard_bottom.jpg
    alt: "Bottom View of the Breadboard"
    title: "Bottom View of the Breadboard"

gallery_case:
  - url: /assets/images/tutorials/flir_jetson/case_lepton.jpg
    image_path: /assets/images/tutorials/flir_jetson/case_lepton.jpg
    alt: "Closed white 3D printed case on the Lepton3 breakout board, with the lens in the center and colored wires on top"
    title: "3D Printed Enclosure for FLIR Lepton3 Breakout Board"
  - url: /assets/images/tutorials/flir_jetson/case.jpg
    image_path: /assets/images/tutorials/flir_jetson/case.jpg
    alt: "The two open halves of the white 3D printed case for the Lepton3 breakout board"
    title: "3D Printed Enclosure for FLIR Lepton3 Breakout Board"

gallery_case2024:
  - url: /assets/images/tutorials/flir_jetson/red-case-parts-2024.jpg
    image_path: /assets/images/tutorials/flir_jetson/red-case-parts-2024.jpg
    alt: "The two red printed parts of the Lepton3 case on a cutting mat"
    title: "The two parts of the red case"
  - url: /assets/images/tutorials/flir_jetson/red-case-board-2024.jpg
    image_path: /assets/images/tutorials/flir_jetson/red-case-board-2024.jpg
    alt: "The Lepton3 breakout board inside the red printed case"
    title: "The breakout board in the case"
  - url: /assets/images/tutorials/flir_jetson/red-case-closed-2024.jpg
    image_path: /assets/images/tutorials/flir_jetson/red-case-closed-2024.jpg
    alt: "The closed red case with the hole for the Lepton3 lens and the pins on the side"
    title: "The closed case"
  - url: /assets/images/tutorials/flir_jetson/red-case-back-2024.jpg
    image_path: /assets/images/tutorials/flir_jetson/red-case-back-2024.jpg
    alt: "Back of the red case with the pin header of the breakout board"
    title: "The back of the case, with the pin header"

gallery_demo:
  - url: /assets/images/tutorials/flir_jetson/FeverNormal.png
    image_path: /assets/images/tutorials/flir_jetson/FeverNormal.png
    alt: "No Fever Detected"
    title: "No Fever Detected"
  - url: /assets/images/tutorials/flir_jetson/FeverWarning.png
    image_path: /assets/images/tutorials/flir_jetson/FeverWarning.png
    alt: "Fever Warning Detected"
    title: "Fever Warning Detected"
  - url: /assets/images/tutorials/flir_jetson/FeverAlert.png
    image_path: /assets/images/tutorials/flir_jetson/FeverAlert.png
    alt: "Fever Alert Detected"
    title: "Fever Alert Detected" 
categories:
  - "Tutorials"
tags:
  - "Computer Vision"
  - "NVIDIA Jetson"
  - "Thermal Imaging"
  - "Electronics"
---

## Introduction

In 2017, I participated in and won a [challenge](https://web.archive.org/web/20251014065758/https://www.myzhar.com/blog/smartc-smart-thermal-camera-won-flir-lepton3-beaglebone-blue-challenge/) promoted by [FLIR®](https://www.flir.com/) and the [BeagleBoard.org Foundation](https://www.beagleboard.org/). The project that I developed used a [FLIR® Lepton3 module](https://oem.flir.com/products/lepton/) and a [BeagleBone Blue](https://www.beagleboard.org/boards/beaglebone-blue) to detect and track people using thermal imaging.

This tutorial explains how to interface the [FLIR® Lepton3 module](https://oem.flir.com/products/lepton/) with NVIDIA® Jetson™ devices, including wiring, configuration, and software integration.

## The FLIR® Lepton3

![FLIR® Lepton3](/assets/images/tutorials/flir_jetson/flir_lepton_3.jpg){: .align-right}

> The [FLIR Lepton®](https://oem.flir.com/products/lepton/) is a radiometric-capable LWIR camera solution that is smaller than a dime, fits inside a smartphone, and is one-tenth the cost of traditional IR cameras. Using focal plane arrays of either 160×120 or 80×60 active pixels, Lepton easily integrates into native mobile devices and other electronics as an IR sensor or thermal imager. The radiometric Lepton captures accurate, calibrated, and non-contact temperature data in every pixel of each image.

The FLIR module uses two communication protocols:

* **I²C** - Controls sensor settings and configuration
* **SPI** - Transmits thermal image data

### Technical Specifications

Key specifications of the FLIR® Lepton3:

* **Resolution**: 160×120 pixels (19,200 thermal pixels)
* **Spectral Range**: 8 µm to 14 µm (longwave infrared)
* **Scene Temperature Range**: -10°C to +400°C (14°F to 752°F)
* **Thermal Sensitivity**: < 50 mK (0.050°C)
* **Field of View**: 57° (horizontal) × 43° (vertical)
* **Frame Rate**: 8.6 Hz
* **Input Clock**: 25 MHz
* **Power Consumption**: Typical 150 mW, max 180 mW
* **Weight**: < 0.9 grams
* **Dimensions**: 10.5mm × 12.4mm × 6.0mm

The compact form factor makes it ideal for embedded applications and mobile devices.

## The Breakout Board

The FLIR® Lepton3 module requires a breakout board for connectivity, when not integrated into a device. I use the GroupGets FLIR breakout board v1.4, which is no longer available. The [PureThermal Breakout Board](https://groupgets.com/products/purethermal-breakout-board) is a suitable alternative.

The breakout board provides all required voltages, I²C pull-ups, and clock signals, simplifying integration.

Recent boards include a VSYNC signal for improved frame synchronization.

## Wiring the FLIR® Lepton3 to NVIDIA® Jetson

The following diagram shows the connections between the FLIR® Lepton3 breakout board and NVIDIA® Jetson:

{% include figure popup=true image_path="/assets/images/tutorials/flir_jetson/connections.png" alt="Wiring diagram: Lepton3 pins CS, MISO, CLK, GND, VIN, SDA and SCL go to Jetson Nano header pins 24, 21, 23, 6, 1, 27 and 28; MOSI is not connected" caption="Wiring Diagram between FLIR® Lepton3 breakout board and NVIDIA® Jetson" %}

### Connection Table

The following table shows connections for the NVIDIA® Jetson™ Nano development kit. Other Jetson™ models with a 40-pin GPIO header (e.g., Jetson™ Orin Nano, Jetson™ AGX Orin) use similar connections but may have different pin assignments. Consult your specific model's pinout documentation.

| FLIR Lepton3 Pin | Signal | Jetson™ Pin | Jetson™ GPIO | Wire Color |
| ---------------- | ------ | ----------- | ------------ | ---------- |
| 1                | CS     | 24          | SPI1-CS0     | Green      |
| 2                | MOSI   | N.C.        | N.C.         | -          |
| 3                | MISO   | 21          | SPI1-MISO    | Yellow     |
| 4                | CLK    | 23          | SPI1-CLK     | White      |
| 5                | GND    | 6           | GND          | Black      |
| 6                | VIN    | 1           | 3V3          | Red        |
| 7                | SDA    | 27          | I2C1-SDA     | Orange     |
| 8                | SCL    | 28          | I2C1-SCL     | Brown      |

{% include figure popup=true image_path="/assets/images/tutorials/flir_jetson/connections.jpg" alt="Close-up of the colored jumper wires plugged into the Jetson Nano 40-pin expansion header" caption="Wiring on Carrier Board" %}

I created a carrier board using a protoboard to mount the FLIR® Lepton3 vertically, but you can connect cables directly to the breakout board headers.

**Optional**: Add a 10 kΩ resistor between MOSI and GND for improved connection stability.

{% include gallery id="gallery_pcb" %}

## Configure the NVIDIA® Jetson

### Enable SPI

Enable the SPI port on your Jetson™ using the Jetson-IO tool. Visit the [JetsonHacks blog](https://jetsonhacks.com/2020/05/04/spi-on-jetson-using-jetson-io/) and follow the guide to enable `SPI1` on pins `19`, `21`, `23`, `24`, and `26` of the expansion header (`J41`) on the NVIDIA® Jetson™ Nano Developer Kit.

### Change SPI Buffer Size

The default SPI buffer size is 4096 bytes. The Lepton3 requires 20KB to retrieve a full segment of thermal image data.

#### Temporary Method (Lost After Reboot)

Remove the spidev module:

```bash
sudo rmmod spidev
```

Reload it with the new buffer size:

```bash
sudo modprobe spidev bufsiz=20480
```

#### Permanent Method

Create a modprobe configuration file:

```bash
sudo nano /etc/modprobe.d/spidev.conf
```

Add the following line:

```bash
options spidev bufsiz=20480
```

Save the file and reboot.

#### Verify Buffer Size

Check the buffer size:

```bash
cat /sys/module/spidev/parameters/bufsiz
```

Expected output: `20480`

### Verify the I²C Connection

Check that the FLIR® Lepton3 is detected on the I²C bus:

```bash
i2cdetect -y -r 0
```

Where `0` is the I²C bus number (`I2C1` corresponds to bus 0 on Jetson™ Nano).

The FLIR® Lepton3 module should appear at address `0x2a`:

```bash
     0  1  2  3  4  5  6  7  8  9  a  b  c  d  e  f
00:          -- -- -- -- -- -- -- -- -- -- -- -- --
10: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
20: -- -- -- -- -- -- -- -- -- -- 2a -- -- -- -- --
30: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
40: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
50: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
60: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
70: -- -- -- -- -- -- -- --
```

## 3D Printed Enclosure

I designed a 3D printed enclosure to protect the breakout board. You can download the STL files from [MakerWorld](https://makerworld.com/en/models/44186-flir-lepton3-breakout-case).

{% include gallery id="gallery_case" %}

In February 2024 I printed a new red case for the FLIR® Lepton3 breakout board.

{% include gallery id="gallery_case2024" caption="The red case for the FLIR® Lepton3, February 2024" %}

## Software

I've developed a C++ library to interface with the FLIR® Lepton3 using I²C commands for sensor control and SPI communication for thermal image retrieval.

**GitHub Repository**: [Lepton3_Jetson](https://github.com/Myzhar/Lepton3_Jetson)

The repository includes example code demonstrating how to capture and display thermal images using OpenCV.

## Demo Application: COVID-19 Temperature Screening

During the COVID-19 pandemic, I created a demo application that measures human body temperature and triggers visual alerts when the temperature exceeds 37.5°C (99.5°F).

### Features

* Real-time temperature measurement
* Visual alerts for elevated temperatures
* Fever simulation mode (adds offset to temperatures in human range)
* Fully commented and documented code

{% include gallery id="gallery_demo" %}

The application demonstrates practical use of thermal imaging for health screening. The code is available in the [GitHub repository](https://github.com/Myzhar/Lepton3_Jetson).

{% include video id="SFStaq--3-U" provider="youtube" %}

## Jetson Fever Control with a ZED 2 (2020 Prototype)

In September 2020 I extended the demo into the "Jetson Fever Control" application. It detects the 3D position of the people in front of the camera, calculates the body temperature of each of them, and raises an alarm if the nearest person is above 37.5°C, the common fever threshold used for COVID-19 screening.

To detect people I added a [StereoLabs](https://www.stereolabs.com/){:target="_blank"} [ZED 2](https://www.stereolabs.com/products/zed-2){:target="_blank"} stereo camera. The [ZED SDK object detection module](https://docs.stereolabs.com/docs/development/zed-sdk/modules/object-detection){:target="_blank"} provides bounding boxes, skeletons and 3D tracking of people out of the box, so I did not need to train any neural network.

{% include video id="gtIGR2IzNro" provider="youtube" %}

### Hardware

* 1x NVIDIA® Jetson™ Nano 2GB Developer Kit
* 1x FLIR® Lepton3 sensor
* 1x GroupGets FLIR breakout board v1.4
* 1x prototype PCB used as carrier board for the breakout board (the one described above)
* 1x StereoLabs ZED 2
* 1x tripod for the ZED 2

The ZED 2 needs CUDA to compute depth and to run the deep learning models that detect and track people, so a Jetson is the natural embedded host. The Jetson Nano 2GB was the cheapest option at the time (59 USD at launch). 2GB of RAM looked too little for deep learning, but my tests proved it was enough. A swap file is needed to start the application; once running, it used about 1.2GB of CPU RAM and 557.4MB of GPU RAM, 1.8GB in total, measured with the [jtop tool](https://github.com/rbonghi/jetson_stats){:target="_blank"} by my friend [Raffaello Bonghi](https://rnext.it/){:target="_blank"}.

### Assembly and Cable Connections

I mounted the FLIR® Lepton3 carrier board above the left camera sensor of the ZED 2, so that the thermal image is horizontally aligned with the left RGB image.

{% include figure popup=true image_path="/assets/images/tutorials/flir_jetson/zed2-lepton3-assembly.jpg" alt="FLIR Lepton3 in its 3D printed enclosure mounted on top of a StereoLabs ZED 2, above the left camera sensor" caption="The FLIR® Lepton3 aligned with the left camera sensor of the ZED 2" %}

{% include gallery id="gallery_fever2020" caption="The Fever Control prototype, September 2020" %}

This assembly is rough: its only purpose was to test the software. For a stable setup, a 3D printed bracket can easily keep all the components together.

Connections are simple:

* the ZED 2 connects to a USB 3 port of the Jetson™;
* the FLIR® Lepton3 uses I²C and SPI, wired exactly as described in [Wiring the FLIR® Lepton3 to NVIDIA® Jetson](#wiring-the-flir-lepton3-to-nvidia-jetson).

### Fever Control Software

The application is written in C++ with [Qt5](https://www.qt.io/){:target="_blank"}, and the code is in the `qt_check_fever` folder of the [Lepton3_Jetson](https://github.com/Myzhar/Lepton3_Jetson){:target="_blank"} repository. It runs on every Jetson™ board, not only on the Jetson™ Nano 2GB.

The top-level CMake project builds `qt_check_fever` only when both Qt5 and the ZED SDK are found. Note that the code was written in 2020 for ZED SDK 3.x and the CMake file explicitly requires version 3, so it will need porting to work with current ZED SDK releases.

### User Interface

The interface is simple. It displays the RGB image of the ZED 2 and, when a person's face is detected, draws the colorized thermal data over it:

| Color  | Temperature range      | Meaning                                 |
| ------ | ---------------------- | --------------------------------------- |
| Gray   | outside [34.5°C, 42°C] | not in the human body temperature range |
| Green  | below 37°C             | normal                                  |
| Orange | [37°C, 37.5°C)         | warning                                 |
| Red    | 37.5°C and above       | alarm (fever threshold)                 |

The faces of the tracked people are highlighted by a bounding box that shows their mean measured temperature and their distance from the camera. Above the live view, the application shows the temperature and distance of the nearest person, together with a clear alarm status.

{% include figure popup=true image_path="/assets/images/tutorials/flir_jetson/fever-control-gui-2020.jpg" alt="Jetson Fever Control window: a face highlighted in green with 36.2 degrees, nearest person at 0.6 m, NO FEVER status, full thermal image and configuration panel on the right" caption="The Jetson Fever Control GUI, a frame from my demo video, September 2020" %}

The right side of the window shows the full thermal image, a "Simulate Fever" slider to test the alarm without a real fever, the option to show the skeleton of the detected people, and the calibration panel described below.

{% include figure popup=true image_path="/assets/images/tutorials/flir_jetson/fever-control-first-gui-2020.jpg" alt="An early version of the Fever Control GUI on the monitor, with the ZED 2, the Lepton3 and the Jetson board on the desk below" caption="An early version of the GUI running on the prototype, September 2020" %}

### System Calibration

The thermal overlay must be calibrated to match the RGB frames. The FLIR® Lepton3 has a narrower field of view than the ZED 2, and there is always a vertical offset between the two sensors because their optical axes cannot be mechanically aligned.

For this reason, the GUI can be expanded to show the calibration controls:

* **top**: the full grayscale thermal image from the FLIR® Lepton3;
* **just below the thermal image**: a control that adds a few degrees Celsius to the measured body temperature, to verify that warnings and alarms work;
* **middle**: a checkbox to display the skeletons of all detected people, useful to check how well people are detected and tracked;
* **bottom**: controls for the horizontal and vertical offsets and the scale of the thermal overlay.

**Note**: this was a quick prototype built in 2020 to explore thermal imaging and 3D people detection on Jetson™. It is not a certified medical device and must not be used for real health screening.
{: .notice--warning}

## Conclusion

If you have questions about the implementation, feel free to [contact me](mailto:info@myzhar.com).
