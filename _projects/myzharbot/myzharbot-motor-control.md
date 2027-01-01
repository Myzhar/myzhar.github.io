---
title: "MyzharBot Motor and Sensor Control"
last_modified_at: 2026-12-27 20:35:53 +01:00
date: 2026-12-22 22:00:00 +01:00
description: "One STM32G474 board for MyzharBot: it replaces the Kangaroo x2 on the Sabertooth 2x32 and the ultrasonic bumper board, so the robot stops by itself."
excerpt: "One STM32G474 board drives the motors of MyzharBot through the Sabertooth 2x32 and reads its sonar and time-of-flight bumper: it replaces two boards."
author: "Walter Lucetti"
index: 510
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/projects/myzharbot/motor-control/motor-sensor-control-banner.jpg
  overlay_flip: true
  teaser: /assets/images/projects/myzharbot/motor-control/motor-sensor-control-banner.jpg
  og_image_alt: "Diagram of an STM32G474 chip wired to encoders, RC, sonars and ToF sensors on the left, and to Sabertooth, E-stop, Jetson and CAN on the right"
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
  - "Motor Control"
---

## Why a new motor control for MyzharBot

[MyzharBot v5](/projects/myzharbot/myzharbot-v5/) moves on two [Micromotors E192](https://www.micromotors.eu/motoriduttori/serie-e192/){:target="_blank"} gearmotors, driven by a [Sabertooth 2x32](https://www.dimensionengineering.com/products/sabertooth2x32){:target="_blank"} with a [Kangaroo x2](https://www.dimensionengineering.com/products/kangaroo){:target="_blank"} motion controller that closes the speed loop on two [AMT102-V](https://www.sameskydevices.com/product/motion-and-control/rotary-encoders/incremental/modular/amt102-v){:target="_blank"} encoders. The Jetson only sends speed commands, and for a long time this was enough to drive the robot around, at home and at [Maker Faire Rome](https://makerfairerome.eu/){:target="_blank"}.

Now I want more from the base of the robot: precise wheel odometry for navigation, a proper [`ros2_control`](https://control.ros.org/){:target="_blank"} hardware interface, full knowledge of what the motors and the battery are doing, and a radio controller that can take over the robot at any moment. The Kangaroo x2 can't give me any of them, so I'm replacing it with my own board: the **MyzharBot Motor and Sensor Control**, built around an STM32G474 microcontroller. It reads the encoders, closes the speed loop, talks directly to the Sabertooth and, in the same firmware, watches the bumper sensors of the robot.

The project started as something smaller, and it changed twice before reaching its current form. This page tells [how the design evolved](#how-the-design-evolved), why I want to leave the Kangaroo, and how the new board works.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/kangaroo-vs-motor-sensor-control.svg" alt="Animated comparison of the two architectures. Before: the Jetson sends serial commands to the Kangaroo x2, which drives the Sabertooth 2x32 on S1 and S2 and reads two AMT102-V encoders at 100 PPR, 400 counts per revolution; the Jetson reads back only position and speed, and the battery, current and temperature telemetry of the Sabertooth stops at the Kangaroo. After: the Motor and Sensor Control board with an STM32G474 replaces the Kangaroo, reads the encoders at 2048 PPR, 8192 counts per revolution, with index, sends Packet Serial commands on S1, receives the telemetry on S2 and forwards odometry and telemetry to the Jetson. The bumper sensors and the RC receiver also feed the new board, and the E-stop switch acts directly on the Sabertooth." caption="Before and after: the Kangaroo x2 sits between the Jetson and the Sabertooth and keeps the telemetry for itself; the new board replaces it, lets all the data through and reads the bumper sensors too." %}

## How the design evolved

| Step | When | Board | Outcome |
| --- | --- | --- | --- |
| **1. [Version 1.2](#version-12-the-motor-io-carrier-never-built)**, the Motor IO Carrier | December 2026 | 68 x 50 mm, 2 layers: motors only, with a WeAct module plugged in | Designed, never built |
| **2. [Version 2.0, first layout](#the-first-layout-90-x-90-mm)**, the Motor and Sensor Control | End of December 2026 | 90 x 90 mm, 2 layers: motors and bumper sensors, with the microcontroller on the board | Designed, replaced by the smaller one |
| **3. [Version 2.0, second layout](#the-second-layout-60-x-60-mm)** | 1 January 2027 | 60 x 60 mm, 4 layers: the same functions, with better connectors | **The current design**, not built yet |

1. **The first idea was a simple carrier.** Version 1.2 only had to replace the Kangaroo: an off-the-shelf WeAct module on a small board with the connectors for the motors.
2. **Then the board became more ambitious.** I also had to redesign the bumper board of the robot, and I merged the two projects: [one board instead of two](#one-board-instead-of-two). Version 2.0 added the bumper sensors, a hardware E-stop and a CAN bus, but with its big connectors it grew to 90 x 90 mm.
3. **Finally, my friends made it better.** I discussed the 90 x 90 mm board with the [Pizza Robotics](https://pizzarobotics.org){:target="_blank"} group, and thanks to their advice I changed the connectors. The board is now 60 x 60 mm, the cables have a latch, and [each type of cable has its own connector](#a-different-connector-for-every-type-of-cable).

Before building it, I'll test the firmware on [a WeAct board](#the-weact-board-my-firmware-test-bench), the same module that version 1.2 was designed for.

## One board instead of two

MyzharBot already has a second small board with an STM32 on it: the [Ultrasonic Bumper Board](/tutorials/electronics/ultrasonic-bumper-board/), which I designed in 2016 for MyzharBot v4 and which still works on v5. It reads four HC-SR04 sonars, the sensors that see what cameras and lidars miss, like glass doors and mirrors, and sends the distances to the Jetson over its own serial line.

That board needs a new version: I want to add four time-of-flight sensors that look down in front of the tracks and detect holes and steps. So I had two boards on the desk at the same time, one for the motors and one for the bumper, each with its own STM32, its own firmware, its own UART to the Jetson and its own ROS 2 driver. Comparing the two designs, the question came by itself: why two?

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/two-boards-to-one.svg" alt="Animated comparison of the path of a bumper stop. Top, the first plan with two boards: the bumper sensors go to the bumper board, which sends the data to the Jetson on a first UART; the Jetson sends the stop to the Motor IO Carrier v1.2 on a second UART, and the carrier commands the Sabertooth: four steps, and no stop if the Jetson hangs. Bottom, version 2.0: the bumper sensors, the encoders and the RC receiver go to the Motor and Sensor Control, which stops the Sabertooth by itself in two steps, with a single UART to inform the Jetson. The hardware E-stop is a separate path that cuts the motors without any microcontroller." caption="The path of a bumper stop. With two boards it crosses the Jetson; with one board it never leaves the microcontroller that drives the motors." %}

The most important reason is **safety**. With two boards, an obstacle seen by the bumper must travel to the Jetson, through a ROS 2 node, back to the motor board and finally to the Sabertooth. If the Jetson is busy, rebooting or frozen, the robot doesn't stop. With one board, the microcontroller that sees the obstacle is the same one that drives the motors: it stops them first, and tells the Jetson later.

| | Two boards | One board |
| --- | --- | --- |
| Bumper stop | Through the Jetson | Decided on the board, also with the Jetson off |
| Microcontrollers and firmware | 2 | 1 |
| Serial ports used on the Jetson | 2 | 1 |
| ROS 2 drivers | 2 | 1, with odometry, ranges and telemetry on the same clock |
| Boards to build, power and mount | 2 | 1 |
| Cost | Two PCBs and two assembly orders | One PCB and one assembly order |

There is a price to pay. The board is more crowded, the firmware does more things at once, and a single fault can take down both the motor control and the bumper. That's why some protections don't depend on the microcontroller at all: the [E-stop](#a-hardware-e-stop) cuts the motors in hardware, and the serial timeout of the Sabertooth stops them if the commands stop.

## The limits of the Kangaroo x2

The Kangaroo x2 is a clever product: it adds closed-loop position and speed control to a Sabertooth with a few DIP switches and an automatic tune, and you don't need any background in control systems to use it. For a robot that must only move, it's a good choice. For a robot that must measure its own motion precisely and report its state to ROS 2, it shows its limits.

### Only 100 PPR on the encoders

On MyzharBot the Kangaroo forces my AMT102-V encoders down to **100 PPR** (pulses per revolution), while they can go up to 2048. The reason is its count rate: the Kangaroo processes **80,000 counts per second in total**, after x4 quadrature decoding ([product page](https://www.dimensionengineering.com/products/kangaroo){:target="_blank"}). Its [manual](https://www.dimensionengineering.com/datasheets/KangarooManual.pdf){:target="_blank"} only says that the Kangaroo limits the maximum count rate internally, and that very high resolution encoders may need to be set to a lower resolution. How much lower, it doesn't say: I learned the real numbers from [Dimension Engineering](https://www.dimensionengineering.com/){:target="_blank"} support, in the two encoder tickets described in the [past experience](#past-experience-with-the-kangaroo-x2) section below.

In **mixed mode**, the one for differential drive robots like MyzharBot, each channel gets **40,000 counts per second**. On MyzharBot the encoders are on the **motor shaft**, before the 18.33:1 gearbox, where the speed is highest. With no load the motors turn at about 218 rpm on the output, so about **4000 rpm**, 66 revolutions per second, at the encoder. Dividing 40,000 counts/s by 66 rev/s leaves 600 counts per revolution, so **150 PPR** is the limit, with no margin. That's why I run the encoders at 100 PPR, 400 counts per motor revolution.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/quadrature-resolution.svg" alt="Animated diagram. Top: the A and B channels of a quadrature encoder scroll by, 90 degrees apart, and every rising and falling edge of either channel adds one count, so one encoder line gives four counts. Bottom: a growing bar chart of counts per motor revolution, 400 counts with the Kangaroo x2 at 100 PPR, 0.9 degrees per count, against 8192 counts with the new board at 2048 PPR, 0.044 degrees per count. Per wheel revolution with the 18.33:1 gearbox: 7332 against 150,159 counts, 20.5 times more. Kangaroo: 40,000 counts per second per channel in mixed mode, so at about 4000 rpm 150 PPR is the limit." caption="Quadrature x4 decoding: four counts per encoder line. The STM32 counts the 2048 PPR of the AMT102-V in hardware, twenty times the resolution the Kangaroo allows on MyzharBot." %}

| Motor shaft, about 4000 rpm | Kangaroo x2 | New board |
| --- | --- | --- |
| Encoder setting | 100 PPR | 2048 PPR |
| Counts per motor revolution | 400 | 8192 |
| Resolution on the motor shaft | 0.9° | 0.044° |
| Counts per wheel revolution (18.33:1) | 7332 | 150,159 |
| Counts per wheel revolution (25:1) | 10,000 | 204,800 |
| Track travel per count (18.33:1, about 160 mm effective diameter) | about 0.07 mm | about 0.003 mm |
| Count rate per channel at full speed | about 27,000 counts/s | about 550,000 counts/s |

The resolution is not only about precise positions. A speed loop estimates the speed from the counts it sees in each period: with 400 counts per revolution, at low speed the controller sees only a few counts per period, and the speed estimate jumps. Slow and smooth movements, like the ones the [Nav2](https://docs.nav2.org/){:target="_blank"} navigation stack asks for near obstacles, are exactly where a robot needs a clean speed estimate the most.

### No direct access to the Sabertooth telemetry

The Sabertooth 2x32 knows a lot about its state: it measures the **battery voltage**, the **current of each motor** and its **temperature**, and it can send them back on request over its serial interface ([2x32 documentation](https://www.dimensionengineering.com/products/sabertooth2x32){:target="_blank"}).

The Kangaroo takes this serial link for itself. It plugs into the 0V, 5V, S1 and S2 terminals of the Sabertooth and needs the driver in Packet Serial mode at address 128 ([manual](https://www.dimensionengineering.com/datasheets/KangarooManual.pdf){:target="_blank"}). The host talks only to the Kangaroo, and the Kangaroo reads back only position, speed, the motion limits and its own status: there is no path for the telemetry of the Sabertooth to reach the Jetson.

For a robot this is a real loss: the battery voltage tells me when to stop and recharge, the motor currents tell me when the tracks are stuck or the robot is climbing, and the temperature tells me when I'm pushing the driver too hard. With the Kangaroo in the middle, I would need extra sensors to get the same information.

### No customization

The Kangaroo is a closed box: its firmware is what it is.

- **Self-tuning only.** The control gains come from an automatic tune (teach tune, limit switch, mechanical stop modes). With the [DEScribe](https://www.dimensionengineering.com/describe){:target="_blank"} PC software I can edit some tuning parameters, but the manual says nothing about setting the PID gains directly. After a tune, the power must be cycled to use the new tune, and each tune takes from 30 seconds to a few minutes per axis.
- **Retuning when the robot changes.** MyzharBot keeps changing: new tracks (the [Maytronics Dolphin tracks](/projects/myzharbot/myzharbot-v5/#the-next-tracks-maytronics-dolphin-2026) I'm testing now have completely different friction), more batteries, new sensors on top. Every change in the load means a new tune, with the robot on the ground.
- **No control over the control law.** I can't add a feedforward term, a different filter on the speed estimate, an acceleration limit tuned for the tracks, or a different behavior when the robot is lifted from the ground.
- **Limited safety logic.** The Kangaroo reports a lost host link (error E6), and the Sabertooth has its own E-stop inputs, but I can't choose what happens on a timeout, add a check of the encoder index to catch lost counts, or stop the robot when a sonar sees an obstacle.

### RC and serial commands can't work together

MyzharBot is mostly autonomous, but I want a radio transmitter in my hand, ready to take the robot back when something dangerous happens. The Kangaroo can't give the radio a higher priority than the computer: it treats RC and serial as the same input mode and, according to Dimension Engineering support, responding to both at the same time is usually not very stable (see [past experience](#past-experience-with-the-kangaroo-x2)). On a robot that navigates by itself among people, a reliable manual takeover is not a luxury: the new board has a dedicated RC input, and the radio always wins.

### Other limits

- **The serial link is slow and polled.** The default speed is 9600 baud (faster speeds must be set with DEScribe). To build the odometry, the host must ask for the position and the speed of each channel and wait for the answers, and the samples carry no timestamp. For `ros2_control`, which reads the state at a fixed rate, I want the board to push timestamped samples of both wheels at a few hundred hertz.
- **Integers only.** The `units` command maps user units to encoder lines or millivolts, but every command uses whole numbers.
- **Limited diagnostics.** When something goes wrong, the Kangaroo gives a short error code (E1 to E6). The reason behind it is up to me to guess.
- **Fragile wiring.** The Kangaroo hangs on the screw terminals of the Sabertooth. My board sits on its own mounting holes, and its power, E-stop, sensor, CAN and Jetson cables have [connectors with a latch](#the-second-layout-60-x-60-mm).

None of this makes the Kangaroo a bad product: it's designed for people who want closed-loop control without writing firmware. I want to write the firmware.

## Past experience with the Kangaroo x2

The limits above are not theory: I hit them on the real robot, and three tickets with the Dimension Engineering help desk, between 2020 and 2024, tell the story. The support team always answered within a few hours, and their answers were clear and useful; the problem is that this information is not in the documentation.

The speeds in m/s below come from the wheel rpm, with an effective diameter of about 160 mm, the drive sprocket with the track around it. That's the value with the new tracks. The tickets date back to the old tracks, and I no longer have the original calculations, so these speeds are approximate: I'll redo them with the final design of the tracks.

### February 2020: RC and serial at the same time

Right after buying the Sabertooth 2x32 and the Kangaroo x2, I asked if the Kangaroo could accept serial commands from the computer and, at the same time, an RC receiver to take manual control when something dangerous happens. The answer: yes, but with no priority between them. The Kangaroo treats RC and serial as the same "digital input" mode, so it responds to both signals at any time, but this is usually not very stable. That's the origin of the [RC input](#the-rc-input-the-radio-always-wins) of the new board.

### December 2023: control errors and a 0.55 m/s tune

My AMT102-V encoders were set to 500 lines (500 PPR). The Kangaroo stopped with a "control error" every time the robot went faster than about 1.3 m/s, even with the runaway detection disabled, and every new tune limited the robot to about 0.55 m/s, while I knew it could go much faster. Setting fixed speed limits in DEScribe before the tune changed nothing.

Support explained the limit: 80,000 counts/s in total, 40,000 per channel in mixed mode. With a 500-line encoder that means 2400 rpm at most on a single channel, and only **1200 rpm in mixed mode**. With my 18.33:1 gearbox, 1200 rpm on the motor is about 65 rpm on the wheel, **about 0.55 m/s**: exactly the speed the tune wouldn't go beyond. Their advice was a lower encoder resolution and a new tune. They also pointed out that control errors at high load are often caused by the power side, when the battery and the components on its line can't absorb the regenerated current. I suggested they add these numbers to the documentation, because I couldn't find them anywhere.

### February 2024: still too slow at 250 lines

With the encoders at 250 lines (1000 counts per revolution), the tuned robot still reached only **130 rpm** on the wheels. Without the Kangaroo I measured 220 rpm. The documentation says that after a tune the speed is limited by default to 75% of the maximum, but that was not the cause: the Kangaroo was missing encoder counts. I checked the potentiometers and confirmed the speed with an external rpm meter. The numbers explain it again: 40,000 counts/s per channel with 1000 counts per revolution is 2400 rpm on the motor, about **131 rpm** on the wheel.

For a no-load motor speed of about 4000 rpm, support suggested **150 PPR**. I went one step lower, to **100 PPR**, and the robot finally reached **about 1.8 m/s and 620°/s**, about 97% of its theoretical maximum of 1.83 m/s, 218 rpm on the wheels.

| Encoder setting | Counts per motor revolution | Max motor speed (mixed mode) | Max wheel speed | What I saw |
| --- | --- | --- | --- | --- |
| 500 PPR | 2000 | 1200 rpm | about 65 rpm, 0.55 m/s | Tune limited to 0.55 m/s, control errors |
| 250 PPR | 1000 | 2400 rpm | about 131 rpm, 1.1 m/s | 130 rpm after the tune |
| 150 PPR | 600 | 4000 rpm | 218 rpm, motor limit, 1.83 m/s | Support's suggestion |
| 100 PPR | 400 | 6000 rpm | 218 rpm, motor limit, 1.83 m/s | about 1.8 m/s and 620°/s |

So the robot can use its full speed only with 100 to 150 lines on an encoder that can give 2048. Speed or resolution: with the Kangaroo and the encoders on the motor shaft, I can't have both.

## Requirements for the new controller

Before choosing the microcontroller, I listed what the new board must do. The first list was only about the motors; the bumper sensors and the hardware E-stop came with version 2.0:

1. Read **two quadrature encoders at 2048 PPR**, with the index pulse, in hardware, at about 550,000 counts/s per channel.
2. Accept the **5 V outputs of the AMT102-V** without level shifters.
3. Drive the **Sabertooth 2x32 in Packet Serial**, and read back its telemetry.
4. Talk to the **Jetson over a 3.3 V UART**, with a fast and robust protocol.
5. Run a **speed PID for both wheels** at a fixed rate, up to 1 kHz, in floating point.
6. Read a standard **RC receiver**, whose commands must always win over the Jetson.
7. Read **four sonars and four time-of-flight sensors**, and stop the robot without asking the Jetson.
8. Have an **E-stop that works even if the firmware hangs**.
9. Be easy to program and debug with my original **[ST-LINK/V2](https://www.st.com/en/development-tools/st-link-v2.html){:target="_blank"}**, including SWO.
10. Leave room for the future, with a **CAN bus**.

## Why the STM32G4

The STM32G4 family is designed for motor control and digital power, and it covers every requirement. Version 2.0 uses the [STM32G474RET6](https://www.st.com/en/microcontrollers-microprocessors/stm32g474re.html){:target="_blank"}, soldered on the board:

| Requirement | STM32G474RET6 |
| --- | --- |
| Two encoders in hardware | The general-purpose timers decode quadrature encoders in hardware, with the index on the ETR input: TIM4 and TIM3 |
| RC receiver pulses | TIM1 and TIM5 measure five channels by input capture, an external interrupt handles the sixth |
| Sonars | TIM15 generates the trigger pulses, TIM8 measures the four echoes |
| Time-of-flight sensors | 4 I2C ports: one for the front sensors, one for the rear ones |
| 5 V signals | Enough 5 V tolerant (FT) pins for every 5 V input |
| Sabertooth and Jetson links | 5 USART/UARTs and 1 LPUART |
| Floating point PID at 1 kHz | Arm Cortex-M4 with FPU, up to 170 MHz (213 DMIPS), plus the CORDIC and FMAC math accelerators |
| Memory | 512 KB of flash with ECC, 128 KB of SRAM |
| CAN bus | 3 FDCAN controllers |

The package is the real difference from the first design. The 48-pin version of the chip, the one on the WeAct module, doesn't have enough pins for motors and bumper together. The 64-pin LQFP64 package has 52 I/O pins, and version 2.0 uses all of them. A 256 KB version of the chip is cheaper, but I prefer to have plenty of flash and no bad surprises while I write the firmware.

Compared with the boards that many makers use, the STM32G4 was an easy choice. The STM32F103 of the [Blue Pill](https://stm32-base.org/boards/STM32F103C8T6-Blue-Pill.html){:target="_blank"} has no FPU and runs at 72 MHz. The STM32F411 of the [Black Pill](https://github.com/WeActStudio/WeActStudio.MiniSTM32F4x1){:target="_blank"} has an FPU, but no CAN bus. The [RP2040](https://www.raspberrypi.com/products/rp2040/){:target="_blank"} has no hardware quadrature decoder and no FPU: its PIO can count the encoders, but it's more work for the same result.

## Version 1.2: the Motor IO Carrier (never built)

This is where the project started, and **I will never build this board**. The Motor IO Carrier v1.2 is a complete design, ready to be ordered: a 2-layer PCB of 68 x 50 mm with sockets for a WeAct STM32G473 module, for the motors only. Then the idea of [a single board](#one-board-instead-of-two) arrived, before I placed the order, and building the carrier would have meant paying for a PCB, wiring it on the robot and replacing it soon after. So I'm going directly to version 2.0.

I keep it on this page because it wasn't wasted work. The encoder inputs, the RC priority rules, the connection to the Sabertooth and the scripts that generate the board all come from here.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/carrier-top.jpg" alt="Top side of the green Motor IO Carrier PCB, 68 x 50 mm: the Sabertooth, Jetson and AUX connectors at the top, the two rows of sockets for the WeAct module in the center with the RC filter resistors and capacitors, the JP1 jumper on the left edge with its settings printed below it, the RC IN 3x4 servo header with four pull-down resistors and the 74LVC125A buffer on the right, the DEBUG header below it, the two encoder connectors, the E-stop connector and the LOG header at the bottom, and a small MyzharBot logo printed in white at the lower right, next to the DEBUG header." caption="The top side of the Motor IO Carrier v1.2: the RC IN header and its buffer are on the right." %}

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/carrier-bottom.jpg" alt="Bottom side of the Motor IO Carrier PCB, with the ground plane, the connector legends and a pin map table printed in white: every MCU pin with its function, for example PB6 ENC1 A TIM4 CH1 and PA2 SABER S1 U2 TX." caption="The bottom side, with the pin map printed in the silkscreen: no need to look for the documentation when I probe a signal." %}

| | Version 1.2, Motor IO Carrier | Version 2.0, Motor and Sensor Control |
| --- | --- | --- |
| Microcontroller | STM32G473CEU6 on a WeAct module, 48 pins | STM32G474RET6 on the board, 64 pins |
| Bumper sensors | None, left to a separate board | 4 sonars and 4 time-of-flight sensors |
| E-stop | Read by the firmware only | Hardware, on the Sabertooth enable inputs |
| Index of encoder 2 | Interrupt, or hardware without SWO, selected by a jumper | Hardware, with SWO always available |
| RC inputs | 4, through a 74LVC125A buffer | 6, directly on 5 V tolerant pins |
| CAN bus | None | CAN FD, with selectable termination and the supply of the bus passed through |
| Debug | SWD on the module, SWO on the carrier, separate LOG UART | One header with SWD, SWO and reset |
| USB | USB-C of the module | None |
| Board | 68 x 50 mm, 2 layers | 60 x 60 mm, 4 layers |
| Status | Never built | Schematic and PCB layout done, not built yet |

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/carrier-block-diagram.svg" alt="Animated block diagram of the Motor IO Carrier v1.2. Bottom right, the J10 RC IN connector goes through the U2 74LVC125A buffer to the TIM2 and TIM5 capture pins PA3, PA1, PA0 and PB2. The WeAct STM32G473CEU6 module in the center lists its peripherals: TIM4 for encoder 1 on PB6, PB7 and the index on PA8; TIM3 for encoder 2 on PB4, PB5; the index of encoder 2 on PC11 with EXTI or on PB3 with the TIM3 ETR; GPIO PC10 for the E-stop; USART2 for the Sabertooth on PA2, PA15; USART1 for the Jetson on PA9, PA10; USART3 for the LOG port on PB10, PB11; SWD on the module header; SWO on PB3; USB-C spare for DFU and CDC. On the left, the ENC1 and ENC2 connectors go through 330 ohm plus 100 pF filters, and the E-stop through a 10 kilohm pull-up and the same filter. On the right, the Sabertooth connector through 100 ohm on S1 and 330 ohm plus 100 pF on S2, the Jetson and LOG connectors through 100 ohm resistors. At the top, the 5V BEC of the Sabertooth goes through the B5819W diode D1 to the +5V rail that powers the module, the encoders, the RC receiver and the power LED. At the bottom, the AUX header, the DEBUG header and jumper JP1." caption="The block diagram of the carrier: power flows from the Sabertooth through D1 to the +5V rail, the encoder signals go through the RC filters into the timers, and the three UARTs reach the Sabertooth, the Jetson and the LOG port." %}

The KiCad project, the scripts and the manufacturing files of version 1.2 are still available in the [GitHub repository](https://github.com/Myzhar/myz-motor-controller/tree/ca990669e9c9f1a6078aa7f2a9779624a29dafbb/hardware/carrier){:target="_blank"}, if a small carrier for the WeAct module is what you need. Remember that nobody has ever built or tested it.

## Version 2.0: the Motor and Sensor Control

The board has the STM32G474 soldered on it, with no module and no USB, latching JST connectors for most of the robot's cables, and the components that protect the inputs and the power. The schematic and the PCB layout are done and checked: **60 x 60 mm, 4 layers**, with all the components on one side. It took two layouts to get there: this is the block diagram of the current one.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/motor-sensor-control-block-diagram.svg" alt="Animated block diagram of the Motor and Sensor Control v2.0. In the center, the STM32G474RET6 with its peripherals: TIM4 and TIM3 for the encoders, TIM1, TIM5 and an external interrupt for the six channels of the RC receiver, TIM15 for the sonar triggers and TIM8 for the echoes, I2C1 and I2C3 for the front and rear time-of-flight sensors, USART1 for the Sabertooth, USART2 for the Jetson, FDCAN2 for the CAN bus, PC10 to monitor the E-stop. On the left, the encoders and the RC receiver through 330 ohm and 100 pF filters, the four HC-SR04 sonars with 5 V trigger buffers and 1 kilohm resistors on the echoes, and the four VL53L4CD sensors through 100 ohm resistors. On the right, the Sabertooth, the E-stop switch in the 5 V loop that enables the motors, the Jetson and the two CAN FD connectors, which also pass the V+ supply of the bus, with the TJA1051T/3 transceiver. At the top, the 5 V of the Sabertooth goes through the protections to the 3.3 V regulator and to the fused sensor feeds. At the bottom, the LEDs, the RESET and BOOT buttons and the debug header." caption="The block diagram of version 2.0: everything that moves or watches the robot meets in one microcontroller." %}

### The first layout: 90 x 90 mm

The first layout had 2 layers and measured 90 x 90 mm. Its size was decided by the connectors: fifteen through-hole [JST XH](https://www.jst-mfg.com/product/index.php?series=277){:target="_blank"}, with a 2.5 mm pitch, which needed about 230 mm of board edge together with the pin headers.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/motor-sensor-control-pcb-front.png" alt="First layout, front of the green 90 x 90 mm Motor and Sensor Control v2.0 PCB: encoder, E-stop and Sabertooth connectors on the left, front sonars and time-of-flight sensors at the top, rear ones at the bottom, CAN, RC, SWD and Jetson connectors on the right, the STM32G474 in the center, the heartbeat LED next to it, a status LED beside the name of each sonar and time-of-flight connector, a small MyzharBot logo at the upper right, and a millimeter ruler along the four edges." caption="The front of the first layout, 90 x 90 mm, with the JST XH connectors on the four edges." %}

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/motor-sensor-control-pcb-back.png" alt="First layout, back of the 90 x 90 mm Motor and Sensor Control v2.0 PCB: the MyzharBot logo next to the address https://myzhar.tech and the board name at the top, a pin map table with the function of all the 52 I/O pins of the microcontroller in the center, a list of the thirteen test points with their signals, the copyright, the CERN-OHL-P v2 license, the GitHub address and a note about DIP switch 6 of the Sabertooth below it, with a ruler in inches along the four edges." caption="The back of the first layout, with the ruler in inches, the pin map and the signal of each test point." %}

It was complete and it passed all the checks, but it was big, and the connectors had two more problems. XH plugs are held only by friction, on a robot with tracks that vibrates all the time. And some cables with different functions had the **same plug**: the Sabertooth and the time-of-flight sensors both used 6 pins, the Jetson and the CAN bus both used 3.

### The second layout: 60 x 60 mm

Before ordering anything, I showed the board to my friends of the [Pizza Robotics](https://pizzarobotics.org){:target="_blank"} group. The discussions with them and their advice are behind this second layout, and the biggest change is the connectors:

| Cables | Before | Now |
| --- | --- | --- |
| Sonars, time-of-flight sensors, CAN, Jetson | JST XH, 2.5 mm pitch, through-hole | [JST GH](https://github.com/Myzhar/myz-motor-controller/blob/main/docs/datasheets/JST-GH-connector-eGH.pdf){:target="_blank"}, **1.25 mm** pitch, surface-mount |
| Sabertooth, E-stop | JST XH, 2.5 mm pitch, through-hole | [JST PA](https://github.com/Myzhar/myz-motor-controller/blob/main/docs/datasheets/JST-PA-connector-ePA.pdf){:target="_blank"}, **2.0 mm** pitch, through-hole |
| Encoders | JST XH, 2.5 mm pitch, through-hole | 2.54 mm pin headers, for the cables I already have |

The smaller connectors freed a lot of space, and with 4 layers, one of them a whole ground plane, the board went **from 90 x 90 mm to 60 x 60 mm**: less than half the area.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/motor-sensor-control-pcb-60mm-front.png" alt="Front of the green 60 x 60 mm Motor and Sensor Control v2.0 PCB: the two encoder pin headers at the upper left and upper right, the E-stop, Sabertooth and UART connectors on the left, the surface-mount connectors of the front time-of-flight sensors and sonars at the top and of the rear ones at the bottom, two 4-pin CAN connectors marked V+, H, L and G and the six-row RC header on the right, the STM32G474 in the center with the SWD header on its left, the BOOT and RESET buttons above it, and a small MyzharBot logo at its lower right." caption="The front of version 2.0, 60 x 60 mm: Sabertooth, E-stop and Jetson on the left, bumper sensors at the top and at the bottom, CAN and radio on the right, one encoder on each side." %}

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/motor-sensor-control-pcb-60mm-back.png" alt="Back of the 60 x 60 mm PCB: a ruler in inches along the top edge and one in millimeters along the bottom edge, the MyzharBot logo next to the address https://myzhar.tech, the board name, the copyright and the CERN-OHL-P v2 license, a table with the six DIP switches of the Sabertooth, the limits of the power input and of the CAN V+ pin, seventeen test points with their names, and the pin map with the function of all the 52 I/O pins of the microcontroller." caption="The back: pin map, test points, the DIP switch settings of the Sabertooth and the electrical limits, with a ruler in inches at the top and one in millimeters at the bottom. No components are mounted on this side." %}

The size is not the only advantage:

- **The cables stay in place**: GH and PA connectors have a latch.
- **Less work by hand**: the assembly service solders the GH connectors with the other surface-mount parts.
- **More current where it's needed**: the PA contacts carry 3 A instead of the 1 A of the GH ones, so they take the power from the Sabertooth.
- **No wrong connections**: [each type of cable has its own connector](#a-different-connector-for-every-type-of-cable).

The encoder headers are the compromise: they have no latch, and the plug also goes in reversed. I'll fix those cables to the frame, and the firmware must stop a motor that is driven while its encoder doesn't move.

The tracks are routed and the board passes the design rule check of KiCad, but I haven't built it yet: before ordering it, I want to test the firmware on the WeAct module. Thank you to the Pizza Robotics friends: it's a much better board than the one I would have ordered alone.

JLCPCB makes at least five boards, and I need only one or two with the components on. So the spare ones get a second life: the back has two **rulers**, inches on the top edge and millimeters on the bottom one, and the address of this website. If you meet me at an event, ask me for one.

### A different connector for every type of cable

A plug in the wrong place can burn a sensor, the board or the Jetson. So I made a rule: connectors that go to **different sensors or boards are always different**, in the type or in the number of pins.

| Goes to | Connector | Pins |
| --- | --- | --- |
| Jetson | JST GH | 3 |
| CAN bus | JST GH | 4 |
| Sonars | JST GH | 5, one not connected |
| Time-of-flight sensors | JST GH | 6 |
| E-stop | JST PA | 2 |
| Sabertooth | JST PA | 6 |
| Encoders | 2.54 mm pin header | 5 |
| ST-LINK/V2 | 2.54 mm pin header | 6 |
| RC receiver | 2.54 mm pin header | 3 x 6 |

The sonars are the best example. An HC-SR04 needs only 4 wires, the same number as the CAN bus, and the CAN connector is the **dangerous one**: its supply pin can carry up to 24 V, which on the 5 V line of the sonars would also reach the other 5 V sensors. So I added a fifth pin to the sonar connectors, marked **NC** (not connected), only to make them different. It's also a second protection: if somebody forces a CAN plug into a sonar connector, the supply lands on the empty pin or on the ground, never on the 5 V.

Two limits remain. Cables of the same type can still be swapped, for example encoder 1 with encoder 2, and the pin headers have no shape that stops a wrong plug. For those, the name of the connector and of its pins is printed on the board.

### The CAN bus: ready for a future motor driver

**Nothing uses the CAN bus today.** The Sabertooth talks over a serial line, and so does the Jetson. I added the bus for the future: if one day I change the motor driver, for example to move to brushless motors with an [ODrive](https://odriverobotics.com/){:target="_blank"} board, the connection is already there and I don't need a new PCB.

The second layout improves it too. The connectors had three pins, CANH, CANL and GND; now they have four, with the **supply of the bus (V+)** on pin 1, in the same order used by ODrive and Pixhawk. The two connectors are in parallel, so the supply and the ground continue to the next node together with the data.

The board only passes V+ from one connector to the other: it doesn't use it and doesn't feed it, so the bus can run at 5, 12 or 24 V. The limits are 30 V and 1 A, with a fuse where the supply starts.

### What's on the board

- **Motor side**: two encoders with hardware index, the Sabertooth with commands and telemetry, the RC receiver with six channels.
- **Bumper side**: four HC-SR04 sonars and four [VL53L4CD](https://www.st.com/en/imaging-and-photonics-solutions/vl53l4cd.html){:target="_blank"} time-of-flight sensors.
- **Hardware E-stop**, independent from the firmware.
- **CAN FD**, not used yet, with a [TJA1051T/3](https://www.nxp.com/products/TJA1051){:target="_blank"} transceiver, two connectors that carry the [data and the supply of the bus](#the-can-bus-ready-for-a-future-motor-driver) to the next node, and a 120 Ω termination. To turn it on I solder a 0 Ω resistor: a jumper could fall off with the vibrations.
- **Full debug** on a single header for the ST-LINK/V2: SWD, SWO and reset. SWO is always available, with no jumper to move.
- **RESET and BOOT buttons**: hold BOOT, press RESET, and the microcontroller starts its ROM bootloader. The Jetson should then be able to update the firmware over the same UART used for the commands; this is one of the first things to test.
- **LEDs to understand the state at a glance**: one blue heartbeat, one red LED for each sonar, one yellow LED for each time-of-flight sensor, and a green one for the power.

### The bumper: sonars and time-of-flight sensors

The sonars keep the scheme of the [original board](/tutorials/electronics/ultrasonic-bumper-board/#sensor-layout-and-triggering): they fire in two diagonal pairs, so that a sensor doesn't hear the burst of its neighbor. What changes is how the echoes are measured. The old board used four timers, one for each sonar; here a single timer, TIM8, measures all four, because each of its channels captures its own echo, even when two of them overlap. Its counter runs at exactly 1 µs per tick.

The four time-of-flight sensors are for what a sonar can't see: **the floor that is missing**. Mounted ahead of the tracks and pointed down, they measure up to 1.2 m, up to 100 times per second. A distance longer than expected, or no answer at all, means a step or a hole. They all start with the same I2C address, so each one has its own enable line: the firmware wakes them up one at a time and gives each a different address. Front and rear sensors sit on two separate I2C buses, so a problem on one bus doesn't blind both ends of the robot. The two sensors of each pair share one interrupt line, which frees the pins for two more RC channels.

I expect some false alarms, for example on very dark floors, which reflect little infrared light: the thresholds will be tuned on the real robot.

### A hardware E-stop

In the previous design the E-stop was only an input read by the firmware: with the firmware frozen, the button did nothing. Now the switch acts on the driver. The Sabertooth has two inputs, A1 and A2, that can work as motor enables: with DIP switch 6 OFF, each motor runs only while its input is held at 5 V ([Sabertooth 2x32 manual](https://www.dimensionengineering.com/datasheets/Sabertooth2x32.pdf){:target="_blank"}). The board sends 5 V to both through a normally closed switch, a mushroom button that stays pressed until I release it. Press it, cut the wire or unplug the connector, and the 5 V disappears and the motors stop, whatever the microcontroller is doing. The firmware only watches the line, to know that the robot has been stopped and to tell the Jetson.

The bumper stop is different: it goes through the firmware, so it's a help for the robot and not a replacement for the red button.

### The RC input: the radio always wins

My radio is an **Eachine TX6**, a 2.4 GHz pistol transmitter with 6 channels, made for RC cars, boats and tanks, with a PWM receiver that accepts 4 to 14 V. The board powers the receiver from its 5 V sensor supply and reads all six channels on a 3x6 servo header, so the receiver plugs in with standard female-female servo leads:

| J9 row | TX6 channel | Use |
| --- | --- | --- |
| 1 | CH1, steering wheel | Turning: mixed with the throttle for the two tracks |
| 2 | CH2, throttle trigger | Forward and backward |
| 3 | CH3, switch | Takeover: RC on or off |
| 4 to 6 | CH4 to CH6 | Spare, for example an RC kill switch |

The priority rules will live in the firmware:

- the board measures every pulse; a channel is valid with pulses between 800 and 2200 µs, refreshed in the last 100 ms;
- with the receiver valid and the takeover switch on, the radio drives the motors and the Jetson setpoints are ignored, while the Jetson keeps receiving the odometry and a flag that says who is in control;
- if the radio link is lost while it's in control, the robot stops: control never jumps back to the Jetson by itself; it comes back only with the switch off and an explicit enable from the Jetson.

This works only if the receiver stops its pulses, or sends a known failsafe value, when the link is lost: some 2.4 GHz receivers keep sending the last pulses instead. Checking what the TX6 receiver does, and setting its failsafe if needed, is one of the first tests on the list. If I switch to another radio one day, the first channel can also receive a serial iBUS or SBUS signal, because its pin is also the input of the LPUART1.

### No level shifters

The encoders, the sonars and possibly the RC receiver send 5 V signals. The STM32G4 works at 3.3 V, but its FT pins accept up to 5.5 V while the microcontroller is powered, so on the 64-pin package every 5 V input lands on an FT pin through a series resistor, with the internal pull-ups disabled. The sensors and the microcontroller share the same 5 V source, so the sensors can't push 5 V into an unpowered chip for long.

Two pins need more care. PB4 and PB6, the A channels of the encoders, have a 5.0 V limit, while the 5 V output of the Sabertooth can reach 5.15 V: a Schottky diode on the supply of the encoders keeps their outputs below the limit. The serial lines of the Sabertooth need no conversion: S1 accepts 3.3 V logic, and S2 drives at most 3.5 V. In the other direction, two small buffers raise the sonar triggers from 3.3 V to 5 V.

### What can go wrong, and what protects the board

A robot is a hostile place for electronics: motors, vibrations, cables that get pulled. I reviewed the design by asking what happens in each bad situation:

| What goes wrong | What protects the robot or the board |
| --- | --- |
| The firmware hangs | The E-stop still works; the watchdog restarts the microcontroller; the Sabertooth stops the motors when the commands stop |
| The microcontroller is in reset or in the bootloader | Pull resistors keep the Sabertooth line idle and the sonars quiet |
| A sensor cable is shorted | Resettable fuses on the 5 V and 3.3 V lines that leave the board. A hard short on the 5 V could still reset the board, but it also removes the 5 V from the E-stop loop, so the motors stop |
| The 5 V supply is reversed or fails | An input fuse, a surge suppressor and an electronic fuse (TPS26600), which blocks a reversed supply and disconnects the board when the voltage goes above about 6 V |
| The Jetson is on and the board is off | A buffer with power-off protection on the UART input |
| A sensor, the receiver or the Jetson cable is unplugged | Pull resistors give every input a defined level |

The hardware part is in the schematic; the watchdog and the timeouts belong to the firmware, still to be written. All of it must be proven on the bench before I trust it on the robot.

### Connectors and pin map

| Connector | Type | Pins (pin 1 first) | MCU | Notes |
| --- | --- | --- | --- | --- |
| J2 ENC1 | 2.54 mm header | B, 5V, A, X, G | TIM4: PB6 (A), PA12 (B), PA8 ETR (X) | Same order as the AMT102-V |
| J3 ENC2 | 2.54 mm header | B, 5V, A, X, G | TIM3: PB4 (A), PB5 (B), PD2 ETR (X) | Same order as the AMT102-V |
| J4 SABERTOOTH | JST PA, 6 pins | 5V, 0V, S1, S2, A1, A2 | USART1: PC4 TX to S1, PA10 RX from S2 | Powers the board; A1 and A2 come from the E-stop loop |
| J5 UART | JST GH, 3 pins | GND, TX, RX | USART2: PA2 TX, PA3 RX | To the Jetson, 3.3 V only |
| J6 E-STOP | JST PA, 2 pins | 5V, LOOP | PC10, monitor only | NC switch between the two pins |
| J7, J18 CAN | JST GH, 4 pins | V+, CANH, CANL, GND | FDCAN2: PB12 RX, PB13 TX | Not used yet; V+ only passes through, 30 V and 1 A at most; R81 enables the 120 Ω termination |
| J8 SWD | 2.54 mm header | 3V3, SWCLK, GND, SWDIO, NRST, SWO | PA14, PA13, PB3 | For the ST-LINK/V2 |
| J9 RC | 2.54 mm header, 3x6 | 6 rows of S, +, - | TIM1: PC0, PA9, PC2, PA11; TIM5: PC12; EXTI: PC14 | CH1 to CH6 |
| J10 to J13 SONAR | JST GH, 5 pins | NC, GND, ECHO, TRIG, 5V | TIM15: PB14, PB15 (triggers); TIM8: PC6, PC7, PB9, PC9 (echoes) | NC is not connected; triggers shared in pairs, 1/3 and 2/4 |
| J14 to J17 ToF | JST GH, 6 pins | 3V3, GND, SCL, SDA, INT, XSHUT | I2C1: PA15, PB7 (front); I2C3: PC8, PC11 (rear) | One enable line each; one interrupt line for each pair, PB11 (front) and PA0 (rear) |

### Designed with scripts

The design is generated by Python scripts: one file holds the pin map and another one the parts and the nets, and a third script writes the [KiCad](https://www.kicad.org/){:target="_blank"} 7 schematic. Two more scripts check the result: one compares every pin with the data published by ST and with the datasheet, the other compares the netlist of the schematic with the design. Changing a pin means changing one line and running the scripts again. The PCB follows the same path, with [Freerouting](https://freerouting.org/){:target="_blank"} for the tracks and a STEP model for [Onshape](https://www.onshape.com/en/){:target="_blank"}; I plan to have the boards made and assembled by [JLCPCB](https://jlcpcb.com/pcb-assembly){:target="_blank"}.

The schematic and the design notes are in the [GitHub repository](https://github.com/Myzhar/myz-motor-controller/tree/main/hardware/motor-sensor-control){:target="_blank"}, and the hardware is open source, under the [CERN-OHL-P v2](https://ohwr.org/cern_ohl_p_v2.txt){:target="_blank"} license.

## Connecting the Sabertooth and the Jetson

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/wiring-sabertooth-jetson.svg" alt="Animated wiring diagram. Top: board connector J4 wired to the Sabertooth 2x32 screw terminals, pin 1 5V to the 5V BEC output, pin 2 0V to 0V, pin 3 S1 from PC4 TX to the S1 command input, pin 4 S2 to PA10 RX from the S2 reply output, pins 5 and 6 to the A1 and A2 motor enable inputs; Packet Serial up to 115200 baud, DIP switches 1 and 2 OFF and 4 ON, 6 OFF so that A1 and A2 enable the motors. The normally closed E-stop switch on J6 feeds A1 and A2: when it opens, the motors are off. Bottom: board connector J5 wired to the Jetson AGX Orin 40-pin header, GND to pin 6, the board TX on PA2 to pin 10 UART RXD, the board RX on PA3 to pin 8 UART TXD; the two data lines cross, and both sides use 3.3 V logic." caption="The two links of version 2.0: Packet Serial and motor enable to the Sabertooth on J4, and a 3.3 V UART to the Jetson 40-pin header on J5." %}

### To the Sabertooth 2x32

Six wires go from J4 to the signal terminals of the Sabertooth:

- **5V and 0V**: the 5 V output of the Sabertooth powers the board and all its sensors. My estimate is 400 to 450 mA with everything running, less than half of the 1 A it can give; I'll measure it on the first board.
- **S1**: the Packet Serial commands, from USART1 TX (PC4) through 100 Ω.
- **S2**: the replies of the Sabertooth, with the telemetry, to USART1 RX (PA10) through 330 Ω + 100 pF.
- **A1 and A2**: the motor enable inputs, held at 5 V through the [E-stop switch](#a-hardware-e-stop).

The Sabertooth works in Packet Serial mode: DIP switches 1 and 2 OFF and 4 ON ([USB Sabertooth library documentation](https://www.dimensionengineering.com/software/USBSabertoothArduinoLibrary/html/){:target="_blank"}), switch 5 ON for address 128, and switch 6 OFF to turn A1 and A2 into emergency stop inputs.

The baud rate of the Sabertooth is raised to 115200 with DEScribe. In DEScribe I will also enable the serial timeout of the Sabertooth: if the board stops sending commands, the motors stop by themselves, another safety net besides the watchdogs in the firmware.

### To the Jetson

The [NVIDIA® Jetson AGX Orin](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/){:target="_blank"} talks to the board through the UART of its 40-pin expansion header, at 3.3 V: board TX to pin 10 (RXD), board RX from pin 8 (TXD), and ground on pin 6. The plan is a binary protocol with [COBS](https://en.wikipedia.org/wiki/Consistent_Overhead_Byte_Stuffing){:target="_blank"} framing and a CRC16 on every frame, at 921600 baud or 1 Mbaud. The board will push the encoder positions, speeds and status of both wheels at a few hundred hertz, with a timestamp, and the distances of the bumper sensors and the Sabertooth telemetry at a lower rate.

On the Jetson side, a `ros2_control` hardware interface will export the position and speed of the two wheels and accept the speed commands, so the standard [`diff_drive_controller`](https://control.ros.org/rolling/doc/ros2_controllers/diff_drive_controller/doc/userdoc.html){:target="_blank"} will compute the odometry and the TF of the robot. It's the same path I'm following in the [ROS 2 tutorials](/tutorials/ros2/), where `ros2_control` comes before Nav2.

## The WeAct board: my firmware test bench

The module that had to live on the [version 1.2 carrier](#version-12-the-motor-io-carrier-never-built) has a new job. The [WeAct Studio STM32G473CEU6 Mini Core Board](https://github.com/WeActStudio/WeActStudio.STM32G474CoreBoard){:target="_blank"} is a small board with an STM32G4, two rows of pins, a USB-C connector and an SWD header. I will use it on the bench, with the real sensors, the Sabertooth and the Jetson wired to it, to **test the features of the firmware before I build version 2.0** with the final setup.

It works because the two chips are almost the same: same core, same 170 MHz, same 512 KB of flash, same peripherals. The main thing the STM32G474 adds is a high resolution timer (HRTIM), which this project doesn't need because the Sabertooth generates the PWM for the motors.

| Feature | On the WeAct board | Only on version 2.0 |
| --- | --- | --- |
| Encoders and speed PID | Counting, index, speed estimate, first tuning | Final pins |
| Sabertooth | Packet Serial commands, telemetry, serial timeout | Power from the Sabertooth through the protections |
| E-stop | The A1/A2 behavior of the Sabertooth, with a switch wired by hand | The loop on the board and its monitor input |
| Jetson | Protocol and `ros2_control` interface | Firmware update from the Jetson with the BOOT and RESET buttons |
| RC receiver | Pulse capture, priority rules, failsafe | Final pins |
| Sonars and time-of-flight sensors | Drivers, thresholds, bumper stop | All eight sensors with the final wiring |
| CAN FD | With an external transceiver | The transceiver and the termination on the board |

If a test shows that something in the schematic must change, a wire on the bench is much cheaper than a new PCB. This is the main reason to do it in this order.

The test bench has its limits. The 48-pin chip doesn't have ten of the pins used by version 2.0, so some signals must move to other pins, and probably not everything can be connected at the same time. I'll keep the pin assignments in one place in the firmware, so moving to the final board changes the pin map and not the code that uses it. A few details of the module also need attention:

- **5 V signals only on FT pins.** On the 48-pin package many pins are only 3.6 V tolerant, so the encoders and the sonar echoes can't go anywhere I like, and they still need their series resistors.
- **USB pins.** Version 2.0 uses PA11 and PA12 for an RC channel and an encoder, but on the module they are wired to the USB-C connector: I can't use both at the same time.
- **USB-C Power Delivery pins.** On the STM32G4, PA9 and PA10 double as the UCPD "dead battery" pins. A high level on them turns on 5.1 kΩ pull-downs on PB6 and PB4, the A channels of my encoders, from reset until the firmware disables them at boot. This is true for both boards.
- **Solder bridges.** SB6 and SB7 connect PB6 and PB4 to the USB-C CC lines, and SB3 and SB5 connect PB6 and PB4 to PA9 and PA10: all four must stay open.

## The firmware (coming soon)

The firmware is the next big step. I will write it and test it, one feature at a time, on the [WeAct board](#the-weact-board-my-firmware-test-bench), and I will describe it here as it grows. These are the main choices I've already made:

- **[FreeRTOS](https://www.freertos.org/){:target="_blank"}**, generated with [STM32CubeMX](https://www.st.com/en/development-tools/stm32cubemx.html){:target="_blank"} ([CMSIS-RTOS2](https://arm-software.github.io/CMSIS_6/latest/RTOS2/index.html){:target="_blank"}, HAL and LL drivers): full access to the timers for the index and the input capture, and a small, predictable footprint.
- **Velocity PID on the microcontroller**, at a fixed rate between 200 Hz and 1 kHz, next to the encoders: the Jetson only sends setpoints and gains.
- **Both gearboxes supported**: the gear ratio of the E192.12.18 and E192.12.25 motors is a parameter, stored in flash and settable from the Jetson.
- **RC override**, with the [priority rules](#the-rc-input-the-radio-always-wins) described above.
- **Bumper stop on the board**: an obstacle or a hole in the direction of travel stops or slows the robot without the Jetson. The thresholds are parameters.
- **Safety first**: a watchdog on the host messages (no setpoint in 100 ms means zero speed), the independent watchdog of the microcontroller, the E-stop monitor that forces a FAULT state, and, outside the firmware, the hardware E-stop and the serial timeout of the Sabertooth.

{% include figure popup=true image_path="/assets/images/projects/myzharbot/motor-control/firmware-control-loop.svg" alt="Animated diagram of the planned firmware. An RC receiver, the Eachine TX6, measured by TIM1 with its CH3 takeover switch, feeds the setpoint arbiter, where the radio wins over the Jetson. The Jetson with ros2_control and the diff_drive_controller sends setpoints to the Jetson link task, USART2 with DMA and COBS plus CRC16 frames, then to the setpoint stage with ramps and limits, then to the velocity PID for both wheels at a fixed rate between 200 Hz and 1 kHz. The PID sends commands to the Sabertooth task, USART1 with DMA and Packet Serial, which drives the Sabertooth 2x32 and the E192 motors. The AMT102-V encoders at 2048 PPR with index are counted by TIM4 and TIM3, extended from 16 to 64 bits, and a velocity estimator closes the feedback loop to the PID and sends the odometry to the Jetson link task, while the Sabertooth telemetry, voltage, current and temperature, goes back to the Jetson link task. A safety supervisor with the host watchdog at 100 ms, the IWDG, the bumper sensors and the E-stop monitor can force a zero command. The diagram is labelled planned, work in progress." caption="The planned control loop: the PID runs on the microcontroller, the Jetson sends setpoints and receives odometry and telemetry. The animation is slowed down." %}

Topics for this section, when the code is ready:

- the FreeRTOS tasks and their priorities;
- the encoder subsystem: 16-bit counters extended to 64 bits, index check, speed estimation at low and high speed;
- the Packet Serial driver of the Sabertooth, with DMA and the telemetry requests;
- the protocol with the Jetson and the `ros2_control` hardware interface;
- the RC input: pulse capture, the takeover logic and the failsafe tests with the TX6;
- the bumper: sonar timing, the time-of-flight sensors on two I2C buses, hole detection and false alarms;
- tuning the PID on the real robot, with the Dolphin tracks.

## Status and next steps

| Step | Status |
| --- | --- |
| Motor IO Carrier v1.2 | Designed, will not be built |
| WeAct STM32G473CEU6 board | Ordered |
| Version 2.0 pin map and schematic | Done, checked against the ST pin data |
| Firmware features tested on the WeAct board | Next |
| Version 2.0 part selection | Done |
| Version 2.0 first PCB layout, 90 x 90 mm | Done, replaced by the second one |
| Version 2.0 second PCB layout, 60 x 60 mm | Done |
| Version 2.0 manufacturing and assembly | To do, after the tests on the WeAct board |
| Firmware on version 2.0 with the final pin map | To do |
| Tests on the robot | To do |

The full plan, with the open questions, is in the [TODO file of the project](https://github.com/Myzhar/myz-motor-controller/blob/main/TODO.md){:target="_blank"}. Follow this page, or the [MyzharBot v5 page](/projects/myzharbot/myzharbot-v5/), for updates.
