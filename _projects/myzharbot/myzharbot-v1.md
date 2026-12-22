---
title: "MyzharBot v1: My First Tracked Robot, Built in 2012"
last_modified_at: 2026-12-19 00:38:59 +01:00
description: "MyzharBot v1, my first tracked robot (2012): RoboController v2 over Modbus, 4S LiPo, Qt control app with a virtual joypad, and why I later needed ROS."
excerpt: "My first tracked robot, built in 2012: RoboController v2, Modbus, a 4S LiPo and a Qt control app."
author: "Walter Lucetti"
date: 2012-01-01 12:00:00 +01:00
index: 100
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/projects/myzharbot/v1/MyzharBot-v1.0.jpg
  teaser: /assets/images/projects/myzharbot/v1/MyzharBot-v1.0.jpg
  og_image_alt: "Open tracked robot chassis with two DC motors, a LiPo battery, red control boards and colorful wiring"
layout: single
classes: single
gallery_pandaboard:
    - url: /assets/images/projects/myzharbot/v1/2012/pandaboard-first-tests.jpg
      image_path: /assets/images/projects/myzharbot/v1/2012/pandaboard-first-tests.jpg
      alt: "MyzharBot v1 resting on a keyboard on the floor, with the PandaBoard ES next to it and a netbook used as console"
      title: "First tests with the PandaBoard ES, September 2012"
    - url: /assets/images/projects/myzharbot/v1/2012/pandaboard-serial-console.jpg
      image_path: /assets/images/projects/myzharbot/v1/2012/pandaboard-serial-console.jpg
      alt: "The PandaBoard ES with a serial cable and a USB adapter, next to the robot and a netbook showing a terminal"
      title: "The PandaBoard ES with its serial connections, September 2012"
    - url: /assets/images/projects/myzharbot/v1/2012/pandaboard-es.jpg
      image_path: /assets/images/projects/myzharbot/v1/2012/pandaboard-es.jpg
      alt: "The PandaBoard ES on the floor next to a track of MyzharBot v1, with its SD card inserted"
      title: "The PandaBoard ES, September 2012"

gallery_v1_2012:
    - url: /assets/images/projects/myzharbot/v1/2012/myzharbot-v1-three-quarter.jpg
      image_path: /assets/images/projects/myzharbot/v1/2012/myzharbot-v1-three-quarter.jpg
      alt: "MyzharBot v1 seen from the side and above: black chassis, rubber tracks, the two motors, the LiPo battery and a lot of wires"
      title: "MyzharBot v1, September 2012"
    - url: /assets/images/projects/myzharbot/v1/2012/myzharbot-v1-front.jpg
      image_path: /assets/images/projects/myzharbot/v1/2012/myzharbot-v1-front.jpg
      alt: "MyzharBot v1 from the front, with the motors on top, the blue LiPo battery and the wiring between the tracks"
      title: "From the front"
    - url: /assets/images/projects/myzharbot/v1/2012/myzharbot-v1-low-front.jpg
      image_path: /assets/images/projects/myzharbot/v1/2012/myzharbot-v1-low-front.jpg
      alt: "MyzharBot v1 from the front at floor level, showing the motors between the two tracks"
      title: "At floor level"
    - url: /assets/images/projects/myzharbot/v1/2012/myzharbot-v1-top.jpg
      image_path: /assets/images/projects/myzharbot/v1/2012/myzharbot-v1-top.jpg
      alt: "MyzharBot v1 from above, with the electronics, the motors and the LiPo battery between the tracks"
      title: "From above"
    - url: /assets/images/projects/myzharbot/v1/2012/myzharbot-v1-track-side.jpg
      image_path: /assets/images/projects/myzharbot/v1/2012/myzharbot-v1-track-side.jpg
      alt: "The triangular track of MyzharBot v1 from the side, with its black laser-cut plate"
      title: "The track from the side"

gallery_diego:
    - url: /assets/images/projects/myzharbot/v1/2012/myzharbot-by-diego-sketch.jpg
      image_path: /assets/images/projects/myzharbot/v1/2012/myzharbot-by-diego-sketch.jpg
      alt: "Pencil drawing of MyzharBot v1 with its tracks, motors, wires and webcam"
      title: "The pencil sketch"
    - url: /assets/images/projects/myzharbot/v1/2012/myzharbot-by-diego-1.jpg
      image_path: /assets/images/projects/myzharbot/v1/2012/myzharbot-by-diego-1.jpg
      alt: "Colored, comic-style drawing of MyzharBot v1 with red lightning lines"
      title: "In color"
    - url: /assets/images/projects/myzharbot/v1/2012/myzharbot-by-diego-2.jpg
      image_path: /assets/images/projects/myzharbot/v1/2012/myzharbot-by-diego-2.jpg
      alt: "Photo of MyzharBot v1 edited with a vintage filter and butterflies"
      title: "A vintage version, 1 October 2012"
categories:
  - "Projects"
tags:
  - "ROS 1"
  - "Mobile Robots"
---

## MyzharBot v1

The first version of MyzharBot was built in 2012, using a simple chassis made of laser-cut plastic sheets joined together with nuts and bolts.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v1/MyzharBot-v1.0.jpg" alt="MyzharBot v1, a tracked robot with a laser-cut plastic chassis" caption="MyzharBot v1" %}

## How it started

I started working on MyzharBot after leaving the "E. Piaggio" Research Center of the University of Pisa, where I had worked for six months as a researcher after my degree thesis. My job then took me to other fields, and MyzharBot became my way to keep working on robotics and artificial intelligence: a tracked platform able to perform any task that came to my mind, with a strong focus on computer vision.

The road to the first robot was long:

- **2005**: after my Computer Engineering degree in December 2004, I spent six months on post-degree research on SLAM. In July I had to make a hard decision, and I left research with an idea: building my own robot, to keep working on SLAM.
- **2006**: I registered the domain robot-home.it, to collect information about my robotic project and share what I learned with other robotics lovers, and I started to meet the Italian robotics community on the Roboteck mailing list and on the roboitalia.com and robot-italy.net forums. A lot of ideas, and a lot of confusion.
- **2006 to 2010**: I changed job twice and went deep into computer vision, machine learning and the Qt framework. Plenty of software knowledge, but no time to build my own electronics and mechanics.
- **2010**: thanks to the internet I met Mauro Soligo of Katodo. He had designed good motor control electronics, but needed someone to write the high-level software. The symbiosis started, and MyzharBot was born.

## Why a tracked robot

I wanted a robot that could run on every type of floor, and tracks looked like the answer. To be honest, I can't explain why tracks have always attracted me so much. They are my joy and my pain: I'm not a mechanical engineer, and making tracks work reliably is really hard. Tension, alignment, slipping on turns... every version of MyzharBot taught me something new about them. But when everything finally works as expected, the satisfaction is huge.

## Mechanics in numbers

| MyzharBot v1 |                                                                                                                                                            |
| ------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Chassis      | laser cut, with a single horizontal base                                                                                                                   |
| Tracks       | two tracks, 7 cm wide                                                                                                                                      |
| Size         | about 40 × 40 cm                                                                                                                                           |
| Weight       | 4 to 5 kg                                                                                                                                                  |
| Battery      | 4S LiPo                                                                                                                                                    |
| Motors       | [Micromotors e192-12-18](https://www.micromotors.eu/motoriduttori/serie-e192/) gearmotors                                                                  |
| Encoders     | [AMT102-V](https://www.sameskydevices.com/product/motion-and-control/rotary-encoders/incremental/modular/amt102-v) quadrature encoders on the motor shafts |

The tracks were driven by the same Micromotors gearmotors that I still use today, and the speed and position feedback came from the same AMT102-V encoders used in the latest versions of MyzharBot.

## The "Mickey-Mouse" power filter

Brushed motors are electrically noisy: every start, stop and change of direction sends spikes back into the power line. To protect the electronics I designed my own power filter, which I nicknamed the **"Mickey-Mouse" filter**. The name comes from its look: seen from above, the two big electrolytic capacitors and the round inductor between them look like the ears and the face of Mickey Mouse. You can spot it on the bottom right of the chassis in the photo above.

The filter was born to solve a real problem. The first high-level brain of the robot was an Intel Atom dual-core Mini-ITX board, and the motor noise on the power line made it reset continuously. Besides filtering that noise, the final board also included the main power switch and protection against reversed polarity, so that the whole robot could run from a single LiPo battery. The Mini-ITX board was soon replaced by the PandaBoard ES, a dual-core ARM board much better suited to a small robot.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v1/mickey-mouse-filter-prototype.jpg" alt="The Mickey-Mouse power filter prototype on perfboard: two blue 1000 uF electrolytic capacitors with a round black Coilcraft inductor between them" caption='The "Mickey-Mouse" filter prototype: two 1000 µF capacitors as the ears and the Coilcraft PCV-2-473-10L inductor as the face' %}

Electrically, it is a third-order **CLC (Pi) low-pass filter** placed between the battery and the control electronics, while the motors take their power straight from the battery:

| Stage             | Components                                                                                                                                            |
| ----------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| Input capacitors  | 1000 µF 63 V electrolytic, in parallel with 0.1 µF                                                                                                    |
| Series inductor   | [Coilcraft PCV-2-473-10L](https://www.coilcraft.com/en-us/products/power/unshielded-inductors/radial-lead/pcv/pcv-2/){:target="_blank"}, 47 µH, 9.6 A |
| Output capacitors | 1000 µF 63 V electrolytic, in parallel with 0.1 µF                                                                                                    |

The big electrolytics absorb the energy of the spikes, the small capacitors take care of the high frequency noise, and the inductor blocks the current ripple between the two sides. With 47 µH and 1000 µF the LC corner frequency is about 0.7 kHz; above it, a third-order filter attenuates the noise by 60 dB per decade. The filter was sized for a continuous current up to 10 A, enough for all the logic modules of the robot.

### How well does it filter?

To see how the filter really behaves, I simulated it in Python with the real component values and the [Coilcraft PCV-2 datasheet](https://www.coilcraft.com/en-us/products/power/unshielded-inductors/radial-lead/pcv/pcv-2/){:target="_blank"} data for the inductor (47 µH, 20 mΩ DC resistance). The parasitics of the capacitors and of the wiring are not in the BOM, so I used typical values: 40 mΩ ESR and 15 nH ESL for each 1000 µF electrolytic, and 10 mΩ for the wires from the battery. The model is in [this Python script](/assets/docs/projects/myzharbot/mickey_mouse_filter_analysis.py), if you want to play with the values.

The key numbers of the LC section:

| Parameter                                | Value                          |
| ---------------------------------------- | ------------------------------ |
| Corner frequency, f₀ = 1 / (2π√LC)       | 734 Hz                         |
| Characteristic impedance, Z₀ = √(L/C)    | 0.22 Ω                         |
| Resonance peak (1 A to 10 A load)        | +10 dB to +7 dB, around 700 Hz |
| Attenuation at 10 kHz / 20 kHz / 100 kHz | −39 dB / −45 dB / −59 dB       |
| DC voltage drop at 10 A (inductor DCR)   | 0.2 V                          |

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v1/mickey-mouse-filter-bode.png" alt="Bode plot of the Mickey-Mouse filter for 1 A, 5 A and 10 A loads: flat to 300 Hz, a resonance peak of +7 to +10 dB near 700 Hz, then a roll-off that reaches about -59 dB at 100 kHz" caption="Frequency response for three load currents. The dashed line is the ideal third-order slope of −60 dB per decade." %}

The Bode plot shows three things:

- **The filter does its job at PWM frequencies**: motor drivers usually switch at several kHz or more, and from 10 kHz to 100 kHz the noise is reduced by 40 to 60 dB, that is by 100 to 1000 times.
- **The real slope is not −60 dB per decade**: above a few kHz the ESR of the electrolytic capacitors becomes larger than their reactance, and the filter behaves more like a first-order one. This is why the two small capacitors are there, and why good low-ESR capacitors matter as much as the inductor.
- **It is underdamped**: the only damping comes from the ESR and from the inductor resistance, so the quality factor is about 3. Noise around 700 Hz is amplified by up to 3 times instead of being reduced. The load current changes this very little, because the load resistance (1.5 to 15 Ω) is much larger than Z₀.

The time response tells the same story. A sudden 1 V sag of the battery voltage, for example when both motors start together, makes the output ring at about 700 Hz with an undershoot of more than half a volt below the final value. Short spikes, on the other hand, are filtered very well: a 5 V spike lasting 20 µs becomes a bump of about 0.35 V.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v1/mickey-mouse-filter-transient.png" alt="Simulated time response: a 1 V supply sag produces a damped ringing at about 700 Hz on the filtered output; a 5 V, 20 microsecond spike produces only a 0.35 V bump" caption="Response to a 1 V supply sag (left) and to a short 5 V motor spike (right), with a 5 A load." %}

#### Stability with a DC-DC converter

There is one more check that is easy to forget. The filtered output feeds switching regulators, and a regulator draws constant power: when its input voltage rises, its input current falls. For small signals it behaves like a negative resistance, −V²/P. Connected to an underdamped LC filter, a negative resistance can cancel the little damping that is left and make the filter oscillate.

The criterion published by R. D. Middlebrook in 1976 says the system stays stable if the output impedance of the filter is much lower than the input impedance of the converter at every frequency. The formal check is the Nyquist plot of the minor loop gain, T = Z_out / Z_in: the system is stable if the curve does not encircle the −1 point.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v1/mickey-mouse-filter-impedance-nyquist.png" alt="Left: the filter output impedance peaks at 0.69 ohm near 735 Hz, below the DC-DC input impedance lines of 11, 3.7 and 1.5 ohm. Right: Nyquist plot of the minor loop gain at 148 W, a small circle that stays far from the -1 point" caption="Left: output impedance of the filter compared with the input impedance of a DC-DC converter at 20 W, 60 W and 148 W. Right: Nyquist plot of the minor loop gain at 148 W (10 A at 14.8 V)." %}

The output impedance peaks at 0.69 Ω at the resonance frequency. For the logic of MyzharBot v1, a few tens of watts, the converter input impedance is above 10 Ω and the margin is very large. Even at the full 10 A rating, 148 W, the Nyquist curve stays well away from −1, with a gain margin of about 6.6 dB: safe, but no longer "much lower".

If I designed it today, I would add a **damping branch**: a resistor of about Z₀ (0.2 Ω) in series with a large capacitor, in parallel with the output capacitor. It would flatten the resonance peak and lower the output impedance at 700 Hz. For the loads of MyzharBot v1, however, the "Mickey-Mouse" filter was already well inside its safe area.

### From perfboard to PCB

The perfboard prototype, together with a second one for power distribution and the main switch, stayed on the robot until 2014. For [MyzharBot v3](/projects/myzharbot/myzharbot-v3/) I merged the two boards into a single two-layer PCB, the **Power Distribution v1.0**: the top layer is the power plane and the bottom layer is the ground plane. Besides the same CLC filter, the new board added a 15 A automotive fuse and a 1.5KE18A Transil diode against reverse polarity and voltage spikes, a power LED, two unfiltered outputs for the motors, and five filtered outputs, each decoupled with its own 100 nF ceramic capacitor.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v1/power-distribution-v1.0-schematic.png" alt="Schematic of the MyzharBot Power Distribution v1.0 board: 15 A fuse, 1.5KE18A Transil, CLC filter with two 1000 uF capacitors and a 47 uH inductor, motor and filtered outputs" caption="Schematic of the Power Distribution v1.0 board (July 2014): the CLC filter is the C1, C2, L1, C3, C4 chain" %}

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v1/power-filter-prototype-and-pcb.jpg" alt="The two perfboard prototypes, power distribution and Mickey-Mouse filter, above the green Power Distribution v1.0 PCB that replaced them" caption="The two perfboard prototypes (top) and the Power Distribution v1.0 PCB that replaced them (bottom), August 2014" %}

## Electronics

The electronics were already split in two levels, a scheme I kept in all the following versions.

The **low level** controlled the movement of the robot:

- **RoboController v2**, the motor control board designed by my friend Mauro Soligo of Katodo, based on a dsPIC33 microcontroller made for motor control. It was driven with simple serial commands using the **Modbus** protocol: Mauro chose it for the board, and it turned out to be a robust and well-documented way to read and write the motor registers.
- **RoboBridge v3**, the power stage that drove the two DC motors.
- The **"Mickey Mouse" filter**, described above, and a **DC-DC USB** switching regulator to give a stable supply to the high-level board.

The **high level** was the computer on board: first the Intel Atom Mini-ITX board, then the PandaBoard ES. There was no automation yet: it ran the control software and talked to the RoboController.

{% include gallery id="gallery_pandaboard" caption="Testing the PandaBoard ES with MyzharBot v1, September 2012" %}

## Software

To control the robot I wrote a **Qt-based control application**. It showed the odometry computed from the encoders and a few telemetry values, and it had a virtual joypad to drive the robot from a touch screen.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v1/qt-control-gui-tablet.jpg" alt="The Qt control application running on a touch screen, connected to MyzharBot v1 with a USB cable" caption="The Qt control application with its virtual joypad, connected to the robot over a serial link (frame from the GUI test video)" %}

In 2012 the robot made its first movements, and the software grew around them:

- the development of the **RoboController-SDK** started, the C++ library to talk to the RoboController v2 over Modbus;
- a **PID speed controller for each motor** ran on the RoboController v2, so the PC only had to send speed setpoints;
- the first GUI let me drive the motors manually with a real **joypad** or with the **virtual joypad** on screen, while showing the encoder counts, the PWM values and the battery level;
- I started to write the **TCP/UDP communication infrastructure** for data and video streaming, the piece that would cost me so much time with [MyzharBot v2](/projects/myzharbot/myzharbot-v2/).

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v1/robocontroller-gui-2012.jpg" alt="The RoboController GUI on a Linux desktop: control type, PWM parameters, encoder and speed readings for both motors, and a green virtual joypad" caption="The first RoboController GUI, August 2012: direct PWM control, encoder readings and the virtual joypad" %}

## In the newspaper

On Saturday 5 January 2013, **Il Tirreno**, the Tuscan daily newspaper, dedicated a page of its Massa local news to MyzharBot: "Robot 'massese' da guidare col tablet" (a robot from Massa to drive with a tablet), by Melania Carnevali. The article told the story of the project and of the crowdfunding campaigns on Indiegogo and Start.ac, with a picture of MyzharBot v1 and its main parts: the 3" tracks, the 20 W motors with 2048 CPR encoders, the LiPo battery, the laser-cut chassis and the PandaBoard as its brain.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v1/il-tirreno-2013-01-05.jpg" alt="Page of the newspaper Il Tirreno of 5 January 2013 with the article about MyzharBot, a picture of the robot with its parts labelled and a photo of Walter Lucetti" caption="Il Tirreno, 5 January 2013, Massa pages (in Italian)" %}

## What went wrong

The hardware worked, but the software quickly became the real problem. Every piece had to be written from scratch: the communication with the ground control station, the video streaming, the motor controller interface... Each new feature meant writing and debugging another layer of infrastructure before I could even start working on the robot behavior.

ROS already existed at that time, and I had heard about it, but I wrongly thought that building everything myself would be easier and faster. I was a young and naive engineer...

## Lessons for MyzharBot v2

At the end of this first version I knew that something was missing in my approach, but I didn't know its name yet. It was **ROS**, and it took me another version of the robot to understand it. The story continues with [MyzharBot v2](/projects/myzharbot/myzharbot-v2/).

## Photos

A few photos of MyzharBot v1 at the end of September 2012.

{% include gallery id="gallery_v1_2012" caption="MyzharBot v1, September 2012" %}

In 2012 my brother Diego turned MyzharBot into art: a pencil sketch, a colored comic-style version, which later became the header of the old website, and a vintage photo edit. Diego is also the author of the MyzharBot logo, which he [redesigned in December 2026](/posts/new-myzharbot-logo/): the manga-style robot you now see at the top of this website.

{% include gallery id="gallery_diego" caption="MyzharBot v1 by my brother Diego, 2012" %}

## Videos

A few videos of my first tests in 2012.

**The first motor tests**: just power and mechanical feedback.

{% include video id="o4W0ir7bfkw" provider="youtube" %}

**In-place rotation**: a mechanical test to verify that the robot could turn on the spot.

{% include video id="x7R6s1xjjNg" provider="youtube" %}

**Testing the control GUI**: direct serial communication between the Qt application and the motor driver.

{% include video id="czmqUQI7SEg" provider="youtube" %}

**A rudimentary climbing test**: checking the power of the motors.

{% include video id="XWvtm3Ovpjg" provider="youtube" %}
