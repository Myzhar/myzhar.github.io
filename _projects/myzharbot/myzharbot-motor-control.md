---
title: "New MyzharBot Motor Control: an STM32G4 Board for the Sabertooth"
last_modified_at: 2026-12-22 22:00:00 +01:00
date: 2026-12-22 22:00:00 +01:00
description: "Why I'm replacing the Kangaroo x2 of MyzharBot with my own STM32G473 board: encoder limits, Sabertooth telemetry, RC override, the carrier PCB."
excerpt: "The Kangaroo x2 limits the encoders and hides the Sabertooth telemetry. My new STM32G473 carrier board drives the Sabertooth 2x32 directly."
author: "Walter Lucetti"
index: 510
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/projects/myzharbot/motor-control/motor-control-banner.jpg
  teaser: /assets/images/projects/myzharbot/motor-control/motor-control-banner.jpg
  og_image_alt: "Green Motor IO Carrier PCB on a dark background, with JST-XH connectors, sockets for the WeAct STM32G473 board and the MyzharBot logo"
  actions:
    - label: "<i class='fab fa-github'></i> Hardware and firmware on GitHub"
      url: "https://github.com/Myzhar/myz-motor-controller"
      target: _blank
layout: single
classes: single
categories:
  - "Projects"
tags:
  - "Mobile Robots"
  - "Electronics"
---

## Why a new motor control for MyzharBot

[MyzharBot v5](/projects/myzharbot/myzharbot-v5/) moves on two Micromotors E192 gearmotors, driven by a [Sabertooth 2x32](https://www.dimensionengineering.com/products/sabertooth2x32){:target="_blank"} with a [Kangaroo x2](https://www.dimensionengineering.com/products/kangaroo){:target="_blank"} motion controller that closes the speed loop on two AMT102-V encoders. The Jetson only sends speed commands, and for a long time this was enough to drive the robot around, at home and at Maker Faire Rome.

Now I want more from the base of the robot: precise wheel odometry for navigation, a proper [`ros2_control`](https://control.ros.org/){:target="_blank"} hardware interface, full knowledge of what the motors and the battery are doing, and a radio control that can take over the robot at any moment. The Kangaroo x2 can't give me any of them, so I'm replacing it with my own board: the **Motor IO Carrier**, a small PCB built around an STM32G473 microcontroller that reads the encoders, closes the speed loop and talks directly to the Sabertooth.

This page tells why, and how the board is designed. The firmware is the next step, and it will get its own section here when it's ready.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/kangaroo-vs-carrier.svg" alt="Animated comparison of the two architectures (an RC receiver also feeds the new board, as a manual override). Before: the Jetson sends serial commands to the Kangaroo x2, which drives the Sabertooth 2x32 on S1 and S2 and reads two AMT102-V encoders at 100 PPR, 400 counts per revolution; the Jetson reads back only position and speed, and the battery, current and temperature telemetry of the Sabertooth stops at the Kangaroo. After: the Motor IO Carrier with an STM32G473 replaces the Kangaroo, reads the encoders at 2048 PPR, 8192 counts per revolution, with index, sends Packet Serial commands on S1, receives the telemetry on S2 and forwards odometry and telemetry to the Jetson; an E-stop switch goes into the carrier." caption="Before and after: the Kangaroo x2 sits between the Jetson and the Sabertooth and keeps the telemetry for itself; the Motor IO Carrier replaces it and lets all the data through." %}

## The limits of the Kangaroo x2

The Kangaroo x2 is a clever product: it adds closed-loop position and speed control to a Sabertooth with a few DIP switches and an automatic tuning, and you don't need any background in control systems to use it. For a robot that must only move, it's a good choice. For a robot that must measure its own motion precisely and report its state to ROS 2, it shows its limits.

### Only 100 PPR on the encoders

The Kangaroo processes **80,000 pulses per second in total**, with 4x decoding ([product page](https://www.dimensionengineering.com/products/kangaroo){:target="_blank"}). Its [manual](https://www.dimensionengineering.com/datasheets/KangarooManual.pdf){:target="_blank"} only says that the Kangaroo limits the maximum count rate internally, and that very high resolution encoders may need to be set to a lower resolution. How much lower, it doesn't say: I learned the real numbers from Dimension Engineering support, after two tickets that you can read in the [past experience](#past-experience-with-the-kangaroo-x2) section below.

The 80,000 pulses/s are decoded counts, and in **mixed mode**, the one for differential drive robots like MyzharBot, each channel gets **40,000 counts per second**. On MyzharBot the encoders are on the **motor shaft**, before the 18.33:1 gearbox, where the speed is highest: the motors turn at about 218 rpm on the output with no load, so about **4000 rpm** at the encoder, 66 revolutions per second. With 40,000 counts/s per channel, that leaves 600 counts per revolution: **150 PPR** is the limit, with no margin. This is why my AMT102-V encoders run at **100 PPR**, 400 counts per motor revolution, while they can be set up to 2048 PPR.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/quadrature-resolution.svg" alt="Animated diagram. Top: the A and B channels of a quadrature encoder scroll by, 90 degrees apart, and every rising and falling edge of either channel adds one count, so one encoder line gives four counts. Bottom: a growing bar chart of counts per motor revolution, 400 counts with the Kangaroo x2 at 100 PPR, 0.9 degrees per count, against 8192 counts with the Motor IO Carrier at 2048 PPR, 0.044 degrees per count. Per wheel revolution with the 18.33:1 gearbox: 7,332 against 150,159 counts, 20.5 times more. Kangaroo: 40,000 counts per second per channel in mixed mode, so at about 4000 rpm 150 PPR is the limit." caption="Quadrature x4 decoding: four counts per encoder line. The STM32 counts the 2048 PPR of the AMT102-V in hardware, twenty times the resolution the Kangaroo allows on MyzharBot." %}

| Motor shaft, about 4000 rpm | Kangaroo x2 | Motor IO Carrier |
| --- | --- | --- |
| Encoder setting | 100 PPR | 2048 PPR |
| Counts per motor revolution | 400 | 8192 |
| Resolution on the motor shaft | 0.9° | 0.044° |
| Counts per wheel revolution (18.33:1) | 7,332 | 150,159 |
| Counts per wheel revolution (25:1) | 10,000 | 204,800 |
| Count rate per channel at full speed | about 27,000 counts/s | about 550,000 counts/s |

The resolution is not only about precise positions. A speed loop estimates the speed from the counts it sees in each period: with 400 counts per revolution, at low speed the controller sees only a few counts per period, and the speed estimate jumps. Slow and smooth movements, like the ones Nav2 asks for near obstacles, are exactly where a robot needs it the most.

### No direct access to the Sabertooth telemetry

The Sabertooth 2x32 knows a lot about its state: it measures the **battery voltage**, the **current of each motor** and its **temperature**, and it can send them back on request over its serial interface ([2x32 documentation](https://www.dimensionengineering.com/products/sabertooth2x32){:target="_blank"}).

The Kangaroo takes this channel for itself. It plugs into the 0V, 5V, S1 and S2 terminals of the Sabertooth and needs the driver in Packet Serial mode at address 128 ([manual](https://www.dimensionengineering.com/datasheets/KangarooManual.pdf){:target="_blank"}). The host talks only to the Kangaroo, and the Kangaroo reads back only position, speed, the motion limits and its own status: there is no path for the telemetry of the Sabertooth to reach the Jetson.

For a robot this is a real loss: the battery voltage tells me when to stop and recharge, the motor currents tell me when the tracks are stuck or the robot is climbing, and the temperature tells me when I'm pushing the driver too hard. With the Kangaroo in the middle, I would need extra sensors to get the same information.

### No customization

The Kangaroo is a closed box: its firmware is what it is.

- **Self-tuning only.** The control gains come from an automatic tune (teach tune, limit switch, mechanical stop modes). The manual mentions only editing some tuning parameters with the DEScribe PC software, not setting the PID gains directly. After a tune, the power must be cycled to use the new tune, and each tune takes from 30 seconds to a few minutes per axis.
- **Retuning when the robot changes.** MyzharBot keeps changing: new tracks (the [Maytronics Dolphin tracks](/projects/myzharbot/myzharbot-v5/) I'm testing now have a completely different friction), more batteries, new sensors on top. Every change of the load means a new tune, with the robot on the ground.
- **No control over the control law.** I can't add a feedforward term, a different filter on the speed estimate, an acceleration limit tuned for the tracks, or a different behavior when the robot is lifted from the ground.
- **No custom safety logic.** A dedicated E-stop input, a watchdog on the host messages with a behavior I choose, a check of the encoder index to catch lost counts: none of them can be added.

### RC and serial commands can't work together

MyzharBot is mostly autonomous, but I want a radio control in my hand, ready to take the robot back when something dangerous happens. The Kangaroo can't give the radio a higher priority than the computer: it treats RC and serial as the same input mode and, according to Dimension Engineering support, responding to both at the same time is usually not very stable (see [past experience](#past-experience-with-the-kangaroo-x2)). On a robot that navigates by itself among people, a reliable manual takeover is not a luxury: the new board has a dedicated RC input, and the radio always wins.

### And a few more reasons

- **The serial link is slow and polled.** The default speed is 9600 baud (faster speeds must be set with DEScribe). To build the odometry, the host must ask the position and the speed of each channel and wait for the answers, and the samples carry no timestamp. For `ros2_control`, which reads the state at a fixed rate, I want the board to push timestamped samples of both wheels at a few hundred hertz.
- **Integers only.** The `units` command maps user units to encoder lines or millivolts, but every command uses whole numbers.
- **Limited diagnostics.** When something goes wrong, the Kangaroo gives a short error code (E1 to E6). The reason behind it is up to me to guess.
- **One more board in the chain.** The Kangaroo is a small board that hangs on the screw terminals of the Sabertooth, with its own wiring point. My new board replaces it with locking JST-XH connectors and adds the features I need.

None of this makes the Kangaroo a bad product: it's designed for people who want closed-loop control without writing firmware. I want to write the firmware.

## Past experience with the Kangaroo x2

The limits above are not theory: I hit them on the real robot, and three tickets with the Dimension Engineering help desk, between 2020 and 2024, tell the story. The support team always answered within a few hours, and their answers were clear and useful; the problem is that this information is not in the documentation.

### February 2020: RC and serial at the same time

Right after buying the Sabertooth 2x32 and the Kangaroo x2, I asked if the Kangaroo could accept serial commands from the computer and, at the same time, an RC receiver to take manual control when something dangerous happens. The answer: not as two modes with a priority. The Kangaroo treats RC and serial as the same "digital input" mode, so it responds to both signals at any time, but this is usually not very stable. That's the origin of the [RC input](#the-rc-input-the-radio-always-wins) of the new board.

### December 2023: control errors and a 0.6 m/s tune

My AMT102-V encoders were set to 500 lines. The Kangaroo stopped with a "control error" every time the robot went faster than about 1.5 m/s, even with the runaway detection disabled, and every new tune limited the robot to about 0.6 m/s, while I knew it could go much faster. Setting fixed speed limits in DEScribe before the tune changed nothing.

Support explained the limit: 80,000 pulses/s in total, 40,000 per channel in mixed mode. With a 500 line encoder that means 2400 rpm at most on a single channel, and only **1200 rpm in mixed mode**. With my 18.33:1 gearbox and the 180 mm wheel diameter of my Kangaroo units, 1200 rpm on the motor is about 65 rpm on the wheel, **about 0.6 m/s**: exactly the speed the tune wouldn't go beyond. Their advice was a lower encoder resolution and a new tune. They also pointed out that control errors at high load are often caused by the power side, when the battery and the components on its line can't absorb the regenerated current. I suggested they add these numbers to the documentation, because I couldn't find them anywhere.

### February 2024: still too slow at 250 lines

With the encoders at 250 lines (1000 counts per revolution), the tuned robot still reached only **130 rpm** on the wheels, while I measured 220 rpm without the Kangaroo, and the documentation promises about 70% of the maximum speed after a tune. I checked the potentiometers and confirmed the speed with an external rpm meter. The numbers explain it again: 40,000 counts/s per channel with 1000 counts per revolution is 2400 rpm on the motor, about **131 rpm** on the wheel.

The motors turn at about 218 rpm with no load, about 4000 rpm at the encoder, and for 4000 rpm support suggested **150 PPR**. I tested **100 PPR** first, and the robot finally reached **2 m/s and 700°/s**, about 90% of its theoretical maximum speed.

| Encoder setting | Counts per motor revolution | Max motor speed (mixed mode) | Max wheel speed | What I saw |
| --- | --- | --- | --- | --- |
| 500 PPR | 2000 | 1200 rpm | about 65 rpm, 0.6 m/s | Tune limited to 0.6 m/s, control errors |
| 250 PPR | 1000 | 2400 rpm | about 131 rpm | 130 rpm after the tune |
| 150 PPR | 600 | 4000 rpm | about 218 rpm, the motor limit | Support's suggestion |
| 100 PPR | 400 | 6000 rpm | motor limited, 218 rpm | 2 m/s and 700°/s |

So the robot can use its full speed only with 100 to 150 lines on an encoder that can give 2048. Speed or resolution: with the Kangaroo, I can't have both.

## Requirements for the new controller

Before choosing the microcontroller, I listed what the new board must do:

1. Read **two quadrature encoders at 2048 PPR**, with the index pulse, in hardware, at about 550,000 counts/s per channel.
2. Accept the **5 V outputs of the AMT102-V** without level shifters.
3. Drive the **Sabertooth 2x32 in Packet Serial**, and read back its telemetry.
4. Talk to the **Jetson over a 3.3 V UART**, with a fast and robust protocol.
5. Run a **speed PID for both wheels** at a fixed rate, up to 1 kHz, in floating point.
6. Offer a **third UART for logs**, an **E-stop input** and a few spare pins.
7. Read a standard **RC receiver**, whose commands must always win over the Jetson.
8. Be easy to program and debug with my original **ST-LINK/V2**, including SWO.
9. Leave room for the future: CAN bus, USB, more sensors.

## Why the STM32G4 and the WeAct STM32G473 board

### The microcontroller

The [STM32G473](https://www.st.com/en/microcontrollers-microprocessors/stm32g473ce.html){:target="_blank"} is a mixed-signal microcontroller designed for motor control and digital power, and it covers every requirement with room to spare:

| Requirement | STM32G473CEU6 |
| --- | --- |
| Two encoders in hardware | 14 timers; the general-purpose timers decode quadrature encoders in hardware, with the index on the ETR input |
| RC receiver pulses | The two 32-bit timers, TIM2 and TIM5, measure the RC pulses by input capture |
| 5 V encoder signals | Several 5 V tolerant (FT) I/O pins |
| Sabertooth, Jetson and LOG links | 5 USART/UARTs and 1 LPUART |
| Floating point PID at 1 kHz | Arm Cortex-M4 with FPU, up to 170 MHz (213 DMIPS), plus the CORDIC and FMAC math accelerators |
| Memory | 512 KB of flash with ECC, 128 KB of SRAM |
| Future CAN bus and USB | 3 FDCAN controllers, USB 2.0 full speed |
| Analog sensing for later | 5 ADCs, 7 comparators, 6 op-amps |

Compared with the boards that many makers use, the choice was easy. The STM32F103 of the Blue Pill has no FPU and runs at 72 MHz. The STM32F411 of the Black Pill has an FPU, but only three USARTs, one too few for Sabertooth, Jetson and logs. The RP2040 has no hardware quadrature decoder and no FPU: its PIO can count the encoders, but it's more work for the same result.

### The board

I chose the WeAct Studio STM32G473CEU6 Mini Core Board: the STM32G4 in the 48-pin package on a small board with two 24-pin headers, a USB-C connector, a 4-pin SWD header, a user LED and a user button. It costs very little, it's available, and it plugs into a carrier board like a big chip, so I can replace it in a minute if I burn it.

I wanted the STM32G474, the version with the high resolution timer (HRTIM), but I couldn't find G474CEU6 boards available. For this project the G473 is the same thing: the Sabertooth generates the PWM for the motors, so the HRTIM is not needed.

Two details of the WeAct board needed attention during the design:

- **USB-C Power Delivery pins.** On the STM32G4, PA9 and PA10 are the UCPD "dead battery" pins: a high level on them enables a 5.1 kΩ pull-down on PB6 and PB4, which carry my encoder A channels. The firmware disables it at boot, and the solder bridges SB3, SB5, SB6 and SB7 of the board must stay open, so the USB-C CC lines are not connected to my encoder pins.
- **TT pins.** On the 48-pin package many pins are only 3.6 V tolerant (TT). Every 32-bit timer encoder option used a TT pin or the SWO pin, so both encoders use 16-bit timers, TIM4 and TIM3, extended to 64 bits in firmware. At 550,000 counts/s a 16-bit counter wraps in about 120 ms, a long time for a loop that reads it every millisecond.

## The Motor IO Carrier board

The WeAct board alone has only pin headers. I could have wired everything on a perfboard, but a robot shakes, and loose wires are the first cause of strange failures. So I designed a carrier board: a 2-layer PCB of 68 x 50 mm, with sockets for the WeAct board, locking JST-XH connectors for every cable, an RC receiver input, and the few components that protect the inputs.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/carrier-top.jpg" alt="Top side of the green Motor IO Carrier PCB, 68 x 50 mm: the Sabertooth, Jetson and AUX connectors at the top, the two rows of sockets for the WeAct module in the centre with the RC filter resistors and capacitors, the JP1 jumper on the left edge, the RC IN 3x4 servo header with its pull-down resistors and the 74LVC125A buffer on the right, the DEBUG header below it, a small MyzharBot logo in the bottom-right corner, and the two encoder connectors, the E-stop connector and the LOG header along the bottom edge" caption="The top side of the Motor IO Carrier v1.2, 68 x 50 mm: the RC IN header and its buffer are on the right" %}

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/carrier-bottom.jpg" alt="Bottom side of the Motor IO Carrier PCB, with the ground plane, the connector legends and a pin map table printed in white: every MCU pin with its function, for example PB6 ENC1 A TIM4 CH1 and PA2 SABER S1 U2 TX" caption="The bottom side, with the pin map printed in the silkscreen: no need to look for the documentation when I probe a signal" %}

### Features

- **Sockets for the WeAct module**, two 2x12 female headers: the module can be removed and replaced.
- **Two encoder connectors** (JST-XH 5), in the same pin order as the AMT102-V header (B, 5V, A, X, G), so the cables are wired straight through.
- **330 Ω + 100 pF on every 5 V input**: the series resistor limits the current into the 5 V tolerant pins, and with the capacitor it filters the fast spikes that the motors couple into the encoder cables.
- **Hardware index on both encoders**: encoder 1 on TIM4 ETR (PA8); encoder 2 on PC11 with an interrupt, or on TIM3 ETR (PB3), selected by jumper JP1.
- **Sabertooth connector** (JST-XH 4: 5V, 0V, S1, S2): commands on S1, telemetry on S2, and the 5 V of the Sabertooth powers the whole board.
- **Jetson connector** (JST-XH 3: GND, TX, RX) at 3.3 V, with 100 Ω series resistors.
- **E-stop input** (JST-XH 2) for a normally closed switch: open or unplugged means STOP.
- **RC receiver input** (3x4 servo header, four channels in the standard S, +, - order), with a 74LVC125A buffer: the radio overrides the Jetson.
- **LOG UART** (USART3) for the debug messages when SWO is off, **DEBUG header** with SWO and NRST, and an **AUX header** with four spare pins.
- **Power path with a Schottky diode** (B5819W): the board runs from the Sabertooth, or from the USB-C of the module on the bench, and the diode prevents the USB from feeding back into the Sabertooth.
- **Power LED**, four **M3 mounting holes** in the corners and, of course, the **MyzharBot logo**.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/carrier-block-diagram.svg" alt="Animated block diagram of the Motor IO Carrier v1.2. Bottom right, the J10 RC IN connector goes through the U2 74LVC125A buffer to the TIM2 and TIM5 capture pins PA3, PA1, PA0 and PB2. The WeAct STM32G473CEU6 module in the centre lists its peripherals: TIM4 for encoder 1 on PB6, PB7 and the index on PA8; TIM3 for encoder 2 on PB4, PB5; EXTI for the index of encoder 2 on PC11 or PB3; GPIO PC10 for the E-stop; USART2 for the Sabertooth on PA2, PA15; USART1 for the Jetson on PA9, PA10; USART3 for the LOG port on PB10, PB11; SWD on the module header; SWO on PB3; USB-C spare for DFU and CDC. On the left, the ENC1 and ENC2 connectors go through 330 ohm plus 100 pF filters, and the E-stop through a 10k pull-up and the same filter. On the right, the Sabertooth connector through 100 ohm on S1 and 330 ohm plus 100 pF on S2, the Jetson and LOG connectors through 100 ohm resistors. At the top, the 5V BEC of the Sabertooth goes through the B5819W diode D1 to the +5V rail that powers the module, the encoders and the power LED. At the bottom, the AUX header, the DEBUG header and jumper JP1." caption="The block diagram of the carrier: power flows from the Sabertooth through D1 to the +5V rail, the encoder signals go through the RC filters into the timers, and the three UARTs reach the Sabertooth, the Jetson and the LOG port." %}

### Connectors and pin map

| Connector | Pins (pin 1 first) | MCU | Notes |
| --- | --- | --- | --- |
| J2 ENC1 | B, 5V, A, X, G | TIM4: PB6 (A), PB7 (B), PA8 ETR (X) | 5 V signals, 330 Ω + 100 pF |
| J3 ENC2 | B, 5V, A, X, G | TIM3: PB4 (A), PB5 (B), X on PC11 or PB3 | 5 V signals, 330 Ω + 100 pF |
| J4 SABERTOOTH | 5V, 0V, S1, S2 | USART2: PA2 TX to S1, PA15 RX from S2 | Powers the board |
| J5 JETSON | GND, TX, RX | USART1: PA9 TX, PA10 RX | 3.3 V only |
| J6 E-STOP | IN, GND | PC10, 10 kΩ pull-up | NC switch to GND |
| J9 LOG | TX, RX, GND | USART3: PB10 TX, PB11 RX | 3.3 V only |
| J7 AUX | 3V3, GND, PB13, PB14, PC4, PB9 | GPIO | PC4 and PB9 are 5 V tolerant |
| J8 DEBUG | SWO, NRST, GND | PB3 (SWO), NRST | SWDIO and SWCLK on the module header |
| JP1 | 1-2 SWO, 2-3 IDX2 | PC11 or PB3 | Index of encoder 2, or SWO |
| J10 RC IN | 4 rows of S, +, - | PA3 (TIM2_CH4 or LPUART1_RX), PA1 (TIM2_CH2), PA0 (TIM2_CH1), PB2 (TIM5_CH1) | Through U2 74LVC125A, receiver powered from +5V |

### No level shifters

The encoders run at 5 V, and their CMOS outputs swing up to 5 V. The STM32G4 works at 3.3 V, but its FT pins accept up to 5.5 V while the microcontroller is powered, so every 5 V input lands on an FT pin through its 330 Ω resistor, with the internal pull-ups disabled. The encoders and the microcontroller are powered by the same +5V rail, so the encoders can't drive their outputs high while the microcontroller is off.

PB4 and PB6 are FT_c pins, with a 5.0 V operating limit: the encoders are powered after the B5819W diode, at about 4.5 to 4.9 V, so their outputs stay below the limit. The serial lines of the Sabertooth need no conversion either: S1 accepts 3.3 V logic, and S2 drives at most 3.5 V.

### The RC input: the radio always wins

My radio is an **Eachine TX6**, a 2.4 GHz pistol transmitter with 6 channels, made for RC cars, boats and tanks, with a PWM receiver that accepts 4 to 14 V. The carrier powers the receiver from its +5V rail and reads four channels on a 3x4 servo header, so the receiver plugs in with standard female-female servo leads:

| J10 row | TX6 channel | Use |
| --- | --- | --- |
| 1 | CH1, steering wheel | Turning: mixed with the throttle for the two tracks |
| 2 | CH2, throttle trigger | Forward and backward |
| 3 | CH3, switch | Takeover: RC on or off |
| 4 | CH4 | Spare, for example an RC kill switch |

The free pins of the module (PA0, PA1, PA3, PB2) are TT pins, tolerant only up to 3.6 V, and I don't know if every receiver drives its outputs at 3.3 V or at its supply voltage. So the signals go through a **74LVC125A** quad buffer: powered at 3.3 V, it accepts inputs up to 5.5 V and gives clean 3.3 V edges to the timers. Four 100 kΩ pull-downs keep the inputs quiet when the receiver is unplugged, so a missing receiver reads as "no pulses" and not as noise. The first channel lands on PA3, which is also the RX pin of LPUART1: a PPM, SBUS or iBUS receiver can connect there with a single wire, if I change radio one day.

The priority rules will live in the firmware:

- the timers measure every pulse; a channel is valid with pulses between 800 and 2200 µs, refreshed in the last 100 ms;
- with the receiver valid and the takeover switch on, the radio drives the motors and the Jetson setpoints are ignored, while the Jetson keeps receiving the odometry and a flag that says who is in control;
- if the radio link is lost while it's in control, the robot stops: control never jumps back to the Jetson by itself, it comes back only with the switch off and an explicit enable from the Jetson.

### Designed with scripts, built by JLCPCB

The whole board is generated by Python scripts: one file describes the parts, the nets and the positions, and the scripts write the KiCad 7 schematic and PCB, route it with Freerouting, run the design rule checks, verify every pin against the STM32G473 datasheet, and export Gerbers, BOM, pick-and-place files and a STEP model for Onshape. Changing a connector or a pin means changing one line and running the scripts again.

The Economic PCBA service of JLCPCB assembles all the SMD parts. All of them are basic parts of the JLCPCB library except the 74LVC125A of the RC input, which adds a small fee for extended parts. For version 1.1, without the RC input, five boards cost about €14 with only the SMD parts soldered, or about €30 with the connectors and sockets soldered too, plus shipping. The KiCad project, the generator scripts and the manufacturing files are in the [GitHub repository](https://github.com/Myzhar/myz-motor-controller/tree/main/hardware/carrier){:target="_blank"}.

## Connecting the Sabertooth and the Jetson

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/wiring-sabertooth-jetson.svg" alt="Animated wiring diagram. Top: carrier connector J4 wired to the Sabertooth 2x32 screw terminals, pin 1 5V to the 5V BEC output, pin 2 0V to 0V, pin 3 S1 from PA2 TX to the S1 command input, pin 4 S2 to PA15 RX from the S2 reply output; Packet Serial up to 115200 baud, DIP switches 1 and 2 OFF, S1 takes 3.3 V logic and S2 drives 3.5 V at most, so no level shifter is needed. Bottom: carrier connector J5 wired to the Jetson AGX Orin 40-pin header, GND to pin 6, the carrier TX on PA9 to pin 10 UART RXD, the carrier RX on PA10 to pin 8 UART TXD; the two data lines cross, and both sides use 3.3 V logic." caption="The two links of the carrier: Packet Serial to the Sabertooth on J4, and a 3.3 V UART to the Jetson 40-pin header on J5." %}

### To the Sabertooth 2x32

The four wires of J4 go to the signal terminals of the Sabertooth, the same terminals the Kangaroo used:

- **5V and 0V**: the 5 V output of the Sabertooth powers the carrier, the WeAct module and the two encoders. The budget is small: the module, two encoders at 6 mA each and the power LED.
- **S1**: the Packet Serial commands, from USART2 TX (PA2) through 100 Ω.
- **S2**: the replies of the Sabertooth, with the telemetry, to USART2 RX (PA15) through 330 Ω + 100 pF.

The Sabertooth works in Packet Serial mode, with DIP switches 1 and 2 OFF ([USB Sabertooth library documentation](https://www.dimensionengineering.com/software/USBSabertoothArduinoLibrary/html/){:target="_blank"}), and its baud rate raised to 115200 with DEScribe. In DEScribe I will also enable the serial timeout of the Sabertooth: if the carrier stops sending commands, the motors stop by themselves, a second safety net beside the watchdogs in the firmware.

### To the Jetson

The Jetson AGX Orin talks to the carrier through the UART of its 40-pin expansion header, at 3.3 V: carrier TX to pin 10 (RXD), carrier RX from pin 8 (TXD), and ground on pin 6. The plan is a binary protocol with COBS framing and a CRC16 on every frame, at 921600 baud or 1 Mbaud, so the carrier can push the encoder positions, the speeds and the status of both wheels at a few hundred hertz, with a timestamp, and the Sabertooth telemetry at a lower rate.

On the Jetson side, a `ros2_control` hardware interface will export the position and speed of the two wheels and accept the speed commands, so the standard `diff_drive_controller` will compute the odometry and the TF of the robot. It's the same path I'm following in the [ROS 2 tutorials](/tutorials/ros2/), where `ros2_control` comes before Nav2.

The USB-C of the WeAct module stays free: it's useful on the bench, for firmware updates with the DFU bootloader and maybe as a second channel for logs.

## The firmware (coming soon)

The firmware is the next big step, and I will describe it here as soon as it runs on the robot. These are the main choices I've already made:

- **FreeRTOS**, generated with STM32CubeMX (CMSIS-RTOS2, HAL and LL drivers): full access to the timers for the index and the input capture, and a small, predictable footprint.
- **Velocity PID on the microcontroller**, at a fixed rate between 200 Hz and 1 kHz, next to the encoders: the Jetson only sends setpoints and gains.
- **Both gearboxes supported**: the gear ratio of the E192.12.18 and E192.12.25 motors is a parameter, stored in flash and settable from the Jetson.
- **RC override**: the radio wins over the Jetson when its takeover switch is on, and a lost radio link stops the robot.
- **Safety first**: a watchdog on the host messages (no setpoint in 100 ms means zero speed), the independent watchdog of the microcontroller, the E-stop input that forces a FAULT state, and the serial timeout of the Sabertooth.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/firmware-control-loop.svg" alt="Animated diagram of the planned firmware. An RC receiver, the Eachine TX6, measured by TIM2 and TIM5 with its CH3 takeover switch, feeds the setpoint arbiter, where the radio wins over the Jetson. The Jetson with ros2_control and the diff_drive_controller sends setpoints to the Jetson link task, USART1 with DMA and COBS plus CRC16 frames, then to the setpoint stage with ramps and limits, then to the velocity PID for both wheels at a fixed rate between 200 Hz and 1 kHz. The PID sends commands to the Sabertooth task, USART2 with DMA and Packet Serial, which drives the Sabertooth 2x32 and the E192 motors. The AMT102-V encoders at 2048 PPR with index are counted by TIM4 and TIM3, extended from 16 to 64 bits, and a velocity estimator closes the feedback loop to the PID and sends the odometry to the Jetson link task, while the Sabertooth telemetry, voltage, current and temperature, goes back to the Jetson link task. A safety supervisor with the host watchdog at 100 ms, the IWDG and the E-stop can force the FAULT state and a zero command. The diagram is labelled planned, work in progress." caption="The planned control loop: the PID runs on the microcontroller, the Jetson sends setpoints and receives odometry and telemetry. The animation is slowed down." %}

Topics for this section, when the code is ready:

- the FreeRTOS tasks and their priorities;
- the encoder subsystem: 16-bit counters extended to 64 bits, index check, speed estimation at low and high speed;
- the Packet Serial driver of the Sabertooth, with DMA and the telemetry requests;
- the protocol with the Jetson and the `ros2_control` hardware interface;
- the RC input: pulse capture, the takeover logic and the failsafe tests with the TX6;
- tuning the PID on the real robot, with the Dolphin tracks.

## Status and next steps

| Step | Status |
| --- | --- |
| WeAct STM32G473CEU6 board | Ordered |
| Motor IO Carrier v1.2 design, with the RC input | Done: DRC clean, pin checks passed |
| PCB manufacturing at JLCPCB | Next |
| Board bring-up, encoders, Sabertooth driver | To do |
| Jetson protocol and `ros2_control` interface | To do |
| Tests on the robot | To do |

The full plan, with the open questions, is in the [TODO file of the project](https://github.com/Myzhar/myz-motor-controller/blob/main/TODO.md){:target="_blank"}. Follow this page, or the [MyzharBot v5 page](/projects/myzharbot/myzharbot-v5/), for the updates.
