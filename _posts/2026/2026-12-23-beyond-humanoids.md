---
title: "Beyond Humanoids: Robots That Overcome Human Limits"
last_modified_at: 2026-12-23 18:00:00 +01:00
description: "Humanoids are booming, but I prefer robots that go beyond the human body: wheels, extra arms, 360° vision, two thumbs. Plus NVIDIA, AMD, Qualcomm."
excerpt: "I don't like robots that copy humans; I love robots that overcome human limits. Examples, Italian projects included, and the chip race behind them."
date: 2026-12-23 18:00:00 +01:00
author: "Walter Lucetti"
layout: single
classes: single
toc: true
breadcrumbs: false

sitemap: true
noindex: false

categories:
  - "News"
tags:
  - "NVIDIA Jetson"
  - "Mobile Robots"
---

2026 has been the year of humanoid robots. Every week brings a new video of a robot walking, dancing, folding clothes or boxing, and the numbers are growing fast: according to [Counterpoint Research](https://counterpointresearch.com/en/insights/global-humanoid-robot-shipments-soar-nearly-300-percent-yoy-in-h1-2026){:target="_blank"}, more than 22,000 humanoid robots were shipped in the first half of 2026, nearly 300% more than a year earlier, and more than 50,000 are expected for the whole year. In the same period, Chinese vendors accounted for more than 97% of global shipments, according to [Smart Analytics Global](https://www.techrepublic.com/article/news-humanoid-robot-shipments-chinese-vendors/){:target="_blank"}.

I've been building robots since 2012, and I have a personal opinion about this trend:

> **I don't like robots that copy humans; I love robots that overcome human limits.**

A humanoid robot that copies the human species doesn't add anything new to what we already are. We already have two legs, two arms, two eyes and one thumb per hand, and we are quite good at using them. What excites me is a robot that adds something we don't have:

- a mobile base instead of legs;
- more than two arms;
- more than two eyes;
- the capability to look at 360°;
- an opposable thumb that works in two directions, or two opposable thumbs in one hand;
- legs with wheels instead of feet.

This is not an abstract idea for me: [MyzharBot](/projects/myzharbot/) has always rolled on tracks, from the [first version in 2012](/projects/myzharbot/myzharbot-v1/) to the [3D-printed tracks of v5](/projects/myzharbot/myzharbot-v5/). Here are some robots that follow the same philosophy, with a few Italian projects I'm proud of.

## Robots that add something new

### A mobile base instead of legs

The [Hello Robot Stretch 3](https://hello-robot.com/){:target="_blank"} is the perfect example of a robot designed for human homes without copying a human body. Its [design](https://arxiv.org/abs/2109.10892){:target="_blank"} is a two-wheeled differential-drive base, a vertical lift and a telescoping arm that together give Cartesian motion at the gripper. It weighs about 24.5 kg, so you can carry it in the back of a car.

In Italy, **ALTER-EGO** was born in 2017 from the [SoftBots Lab of the Istituto Italiano di Tecnologia (IIT)](https://softbots.iit.it/alterego){:target="_blank"} and the **"E. Piaggio" Research Center of the University of Pisa**, where I held a research fellowship in 2005. It has a human-like upper body with soft hands, but it moves on a self-balancing two-wheeled base instead of legs. ALTER-EGO is now at the center of a [pilot clinical study at IRCCS Maugeri in Milan](https://www.unipi.it/en/news/alter-ego-bring-robotics-into-hospital-wards/){:target="_blank"}, helping clinical staff care for patients with ALS. Its hands are the **Pisa/IIT SoftHand**, and the same research gave birth to the Italian company [qbrobotics](https://qbrobotics.com/){:target="_blank"}, a spin-off of the University of Pisa and IIT.

### More than two arms

The [da Vinci Surgical System](https://www.intuitive.com/){:target="_blank"} by Intuitive Surgical has been in operating rooms since 2000: a patient-side cart with four robotic arms, three holding the surgical instruments and one holding the 3D endoscopic camera, all controlled by the surgeon from a console. No human surgeon has four arms, and the instruments have a wider range of motion than the human hand.

### More than two eyes, and 360° vision

Boston Dynamics [Spot](https://bostondynamics.com/products/spot/){:target="_blank"} has [five pairs of stereo cameras](https://dev.bostondynamics.com/docs/concepts/about_spot){:target="_blank"}: two at the front, one at the rear and one on each side, for a 360° view of its surroundings. Spot never needs to turn its head to see what's behind it: something we humans simply cannot do.

### Turning 360°

Even a humanoid can go beyond the human body. The electric **Atlas** by Boston Dynamics has joints with continuous rotation: its hips, wrists and neck can swivel a full 360°, so it can turn around without walking around. The company's own words: Atlas will move "in ways that exceed human capabilities". This is the only kind of humanoid I really like.

### Two opposable thumbs in one hand

Researchers at [EPFL in Lausanne](https://actu.epfl.ch/news/reversible-detachable-robotic-hand-redefines-dex-2){:target="_blank"} built a reversible robotic hand with up to six identical fingers. The outer fingers can work as two opposable thumbs, one at each end of the hand, and the palm and the back of the hand are interchangeable, so it can grasp in both directions. It can even detach from its arm and crawl, spider-like, to grab objects out of the arm's reach.

### Legs with wheels instead of feet

**CENTAURO** was designed and built at [IIT in Genoa](https://www.iit.it/){:target="_blank"} by the Humanoids and Human Centred Mechatronics Lab led by Nikos Tsagarakis. It is a centaur: an upper body with two 7-DoF arms on top of [four articulated legs that end in 360° steerable wheels](https://arxiv.org/abs/1809.06802){:target="_blank"}. It can drive omnidirectionally on flat ground and step over obstacles when needed, the best of both worlds for disaster response.

Today you can buy this concept: the [Unitree B2-W](https://unitree.com/b2-w){:target="_blank"} is a wheeled quadruped that switches between walking and rolling depending on the terrain.

### Bonus: a humanoid that flies

If a humanoid must exist, let it add something new. In June 2025, the Artificial and Mechanical Intelligence Lab of IIT, led by Daniele Pucci, demonstrated the [first flight of iRonCub3](https://opentalk.iit.it/en/iit-demonstrates-that-a-humanoid-robot-can-fly/){:target="_blank"}, the world's first jet-powered flying humanoid robot. Four jet engines, two on the arms and two on a jetpack, lifted it about 50 cm off the ground. Walking, grasping and flying in one robot: that's overcoming human limits, made in Italy.

## NVIDIA and Jetson: the brain behind the rise of robots

None of the robots above would be smart without a lot of computing power on board, and NVIDIA saw this before anyone else. In 2014 it launched the [Jetson TK1](https://nvidianews.nvidia.com/news/nvidia-unveils-first-mobile-supercomputer-for-embedded-systems){:target="_blank"}, "the first mobile supercomputer for embedded systems": 326 GFLOPS and a full CUDA toolkit on a $192 board. I put one on [MyzharBot v3](/projects/myzharbot/myzharbot-v3/), and that choice [changed my life](/projects/myzharbot/myzharbot-v3/#an-encounter-that-changed-my-life): it took me to NVIDIA GTC 2015 and into the Jetson Champions program.

The key was not only the hardware: from the first board, Jetson ran Ubuntu with the same CUDA tools used on desktop GPUs, so every robotics developer could move code from a PC to a robot. Then the generations followed:

- **Jetson Nano (2019)**: [$99](https://nvidianews.nvidia.com/news/nvidia-announces-jetson-nano-99-tiny-yet-mighty-nvidia-cuda-x-ai-computer-that-runs-all-ai-models){:target="_blank"}, AI for makers and students;
- **Jetson AGX Thor (2025)**: [generally available in August 2025](https://nvidianews.nvidia.com/news/nvidia-blackwell-powered-jetson-thor-now-available-accelerating-the-age-of-general-robotics){:target="_blank"}, a Blackwell GPU for humanoids and general robotics, starting at $3,499;
- **Jetson T3000 and T2000 (2026)**: [smaller Thor modules](https://blogs.nvidia.com/blog/jetson-thor-robotics-edge-ai/){:target="_blank"} for mass-market robots; the T3000 delivers 865 FP4 TFLOPS in about half the size and power of the T5000;
- **Jetson Orin Nano 2 (announced in 2026)**: twice the inference performance of the Orin Nano Super, expected in the first half of 2027; I wrote about it [here](/posts/jetson_orin_nano_2_announced/).

Twelve years after the TK1, NVIDIA says that [more than 3 million developers](https://nvidianews.nvidia.com/news/nvidia-announces-jetson-orin-nano-2-robotics-computer-to-redefine-entry-level-edge-ai){:target="_blank"} are building on its robotics stack. If you want to start with CUDA on a Jetson, my [CUDA compute capability table](/tutorials/cuda/cuda-compute-capability/) includes the Jetson modules, from the TK1 to Thor.

## AMD and Qualcomm join the race

NVIDIA is no longer alone, and that's good news for all of us robotics developers.

### AMD

At its [Advancing AI 2026 event in July](https://www.techpowerup.com/351008/amd-advancing-ai-2026-ryzen-ai-embedded-x100-kria-ai-robotics-platform-and-robotics-partner-network){:target="_blank"}, AMD officially entered "physical AI" with three announcements:

- the **Ryzen AI Embedded X100** processors, with a Zen 5 CPU, RDNA 3.5 graphics and an XDNA 2 NPU on the same chip, designed for 24/7 operation and a 10-year lifecycle;
- the **Kria AI** system-on-module and **Robotics Developer Platform**, a COM-HPC module ready for production;
- the **AMD Robotics Partner Network**.

The software side is AMD's open ROCm stack. At [ROSCon 2026](https://newsroom.amd.com/news/media-alert-amd-roscon-2026/){:target="_blank"} in Toronto, AMD showed Foundation Robotics' Phantom MKI humanoid running its full-body control stack on a Ryzen AI Embedded processor.

### Qualcomm

At [CES 2026](https://www.qualcomm.com/news/releases/2026/01/qualcomm-introduces-a-full-suite-of-robotics-technologies-power){:target="_blank"}, Qualcomm introduced a full robotics architecture and the **Dragonwing IQ10**, a processor for industrial mobile robots and full-size humanoids that can handle more than 20 cameras. Figure announced a collaboration with Qualcomm on its next compute architecture, NEURA Robotics signed a [strategic collaboration](https://www.qualcomm.com/news/releases/2026/03/neura-robotics-and-qualcomm--enter-strategic-collaboration-to-ad){:target="_blank"} in March, and in May Qualcomm presented the [Dragonwing IQ10 Robotics Reference Design](https://www.qualcomm.com/news/onq/2026/06/dragonwing-iq10-robotics-reference-design){:target="_blank"} at Computex.

There's an Italian chapter here too: in October 2025 Qualcomm announced the [acquisition of Arduino](https://www.qualcomm.com/news/releases/2025/10/qualcomm-to-acquire-arduino-accelerating-developers--access-to-i){:target="_blank"}, the open-source hardware company born in Ivrea that taught electronics to millions of makers. The first result is the **Arduino UNO Q**, a "dual-brain" board that pairs a Qualcomm Dragonwing processor running Linux with a real-time microcontroller: exactly the architecture of a small robot.

## My wish for 2027

More competition between NVIDIA, AMD and Qualcomm means better and cheaper robot brains for everybody, and ROS 2 keeps the software portable across all of them. I hope the industry uses this power to build robots that do what we can't, not just robots that look like us.

Which robot that overcomes human limits would you add to this list? Write me at [info@myzhar.com](mailto:info@myzhar.com).
