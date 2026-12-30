---
title: "Bambu Lab X2D Combo: My New 3D Printer for MyzharBot v5"
last_modified_at: 2026-12-30 21:47:39 +01:00
description: "I replaced my P2S with a Bambu Lab X2D Combo: why I chose it for ABS and TPU robot parts, how I vent the fumes outside, and its full specifications."
excerpt: "Dual nozzle, heated chamber and up to 7 filaments in one print: the new 3D printer in my workshop, and what it changes for MyzharBot v5."
date: 2026-12-30 19:57:54 +01:00
author: "Walter Lucetti"
layout: single
classes: single
toc: true
breadcrumbs: false

sitemap: true
noindex: false

header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/posts/2026/bambulab-x2d/x2d-ams-2-pro.jpg
  teaser: /assets/images/posts/2026/bambulab-x2d/x2d-ams-2-pro.jpg
  og_image_alt: "Bambu Lab X2D 3D printer with an AMS 2 Pro on top, loaded with black and blue filament spools, in a workshop"

gallery_lab:
  - url: /assets/images/posts/2026/bambulab-x2d/x2d-ams-2-pro.jpg
    image_path: /assets/images/posts/2026/bambulab-x2d/x2d-ams-2-pro.jpg
    alt: "The AMS 2 Pro with black and blue spools on top of the X2D, whose touchscreen shows the filament units connected to the two extruders"
    title: "The AMS 2 Pro on top of the X2D"
  - url: /assets/images/posts/2026/bambulab-x2d/x2d-toolhead.jpg
    image_path: /assets/images/posts/2026/bambulab-x2d/x2d-toolhead.jpg
    alt: "The gray toolhead of the X2D, with its toolhead camera, purging blue filament from the nozzle"
    title: "The toolhead purging blue filament"

gallery_official:
  - url: /assets/images/posts/2026/bambulab-x2d/official-dual-nozzle.jpg
    image_path: /assets/images/posts/2026/bambulab-x2d/official-dual-nozzle.jpg
    alt: "See-through view of the X2D toolhead, with the two hotends side by side"
    title: "The two hotends in the toolhead (official image: Bambu Lab store)"
  - url: /assets/images/posts/2026/bambulab-x2d/official-heated-chamber.jpg
    image_path: /assets/images/posts/2026/bambulab-x2d/official-heated-chamber.jpg
    alt: "The X2D on a black background, with an orange glow that shows the warm air inside the chamber"
    title: "The heated chamber (official image: Bambu Lab store)"

gallery_ams:
  - url: /assets/images/posts/2026/bambulab-x2d/official-ams-2-pro.jpg
    image_path: /assets/images/posts/2026/bambulab-x2d/official-ams-2-pro.jpg
    alt: "The AMS 2 Pro with four spools: white, blue, green and red"
    title: "AMS 2 Pro, four spools (official image: Bambu Lab store)"
  - url: /assets/images/posts/2026/bambulab-x2d/official-ams-ht.jpg
    image_path: /assets/images/posts/2026/bambulab-x2d/official-ams-ht.jpg
    alt: "The AMS HT with a single black spool under its transparent cover"
    title: "AMS HT, one spool (official image: Bambu Lab store)"

categories:
  - "News"
pinned_tags:
  - "3D Printing"
  - "Mobile Robots"
tags:
  - "3D Printing"
  - "Mobile Robots"
---

Yesterday a big box arrived at MyzharLab, and today its contents are already printing: a [Bambu Lab X2D](https://bambulab.com/en/x2d){:target="_blank"} Combo, my new 3D printer. It replaces the [P2S](https://bambulab.com/en/p2s){:target="_blank"} that I bought in March 2026, just three weeks before the amazing X2D was launched. Perfect timing, as always!

I don't know if I've ever said this, but MyzharLab is the name I gave to my little workshop: the place where I build MyzharBot and my other projects, and where I work remotely for StereoLabs/Ouster every day.

{% include figure popup=true image_path="/assets/images/posts/2026/bambulab-x2d/x2d-myzharlab.jpg" alt="The Bambu Lab X2D in the workshop, with the AMS 2 Pro on top, an AMS HT on each side and a print starting on the touchscreen" caption="The X2D in MyzharLab, with the AMS 2 Pro on top and an AMS HT on each side" max_width="600px" %}

{% include gallery id="gallery_lab" caption="The X2D at work" %}

## Why the X2D

I bought it mainly for [MyzharBot v5](/projects/myzharbot/myzharbot-v5/). Many of its parts are printed in ABS and ABS-GF (glass fiber reinforced ABS), and two features of the X2D convinced me.

- **A heated chamber, up to 65 °C.** ABS and ASA shrink as they cool, so large parts [warp and crack between the layers](/projects/makerworld/abs-asa-stress-test-and-calibration/#why-abs-and-asa-need-extra-care). Warm, even air around the part limits the warping and helps the layers bond, and a robot needs parts that don't split at the first bump.
- **Two nozzles, up to 300 °C.** Each nozzle keeps its own material loaded, so switching between two materials doesn't mean flushing the nozzle every time. The printer still builds a small prime tower, and the flushing comes back with three or more filaments.

A second nozzle normally means a heavier print head, and I like how Bambu Lab solved this. The motor that feeds the auxiliary nozzle is not on the print head: it sits on the back panel of the printer, in a Bowden-like setup, and pushes the filament through a long tube. Less moving weight means less inertia and fewer vibrations, so the main nozzle keeps its high speed, high accelerations and print quality. The auxiliary nozzle pays the price: with that long tube it's slower and a bit less precise.

{% include gallery id="gallery_official" caption="The dual nozzle and the heated chamber. Official images from the [Bambu Lab store](https://eu.store.bambulab.com/products/x2d){:target='_blank'}." %}

## Rigid and flexible in one print

Some parts of MyzharBot combine rigid ABS with flexible TPU, and now I can print the two materials together. It will take some tests, because ABS wants a hot bed and a warm chamber, while soft TPU prefers a cooler environment.

The two nozzles don't accept the same materials, so I also have to choose which one goes where. According to the [Bambu Lab compatibility guide](https://wiki.bambulab.com/en/x2d/manual/filament-compatibility){:target="_blank"}, TPU must go through the main nozzle. The auxiliary one is recommended for ABS-GF, above all for supports, while plain ABS works but is not recommended there. So the pair I'll try for my parts is TPU on the main nozzle and ABS-GF on the auxiliary one, accepting a slightly lower surface quality.

## Better supports

The auxiliary nozzle is designed above all for supports. I can dedicate it to a support filament, such as Bambu Lab Support for ABS, and get supports that come off cleanly and leave a better surface underneath. I spent a lot of time tuning this on a single nozzle, with my [multi-material interface test](/projects/makerworld/multi-material-interface-calibration-test-tool/), so I'm curious to compare the results.

## Up to 7 filaments in a single piece

The Combo includes an [AMS 2 Pro](https://eu.store.bambulab.com/products/ams-2-pro){:target="_blank"}, which holds four spools. I already owned three [AMS HT](https://eu.store.bambulab.com/products/ams-ht){:target="_blank"} units, one spool each, which I used with the P2S. Four plus three makes **7 different filaments** available for a single piece. Each AMS feeds only one of the two nozzles, so I have to split the materials between them.

Both AMS models also dry the filament: up to 65 °C in the AMS 2 Pro, and up to 85 °C in the AMS HT, the better choice for technical materials like ABS and nylon.

{% include gallery id="gallery_ams" caption="The AMS 2 Pro and the AMS HT. Official images from the Bambu Lab store." %}

{% include figure popup=true image_path="/assets/images/posts/2026/bambulab-x2d/ams-ht-units.jpg" alt="Two AMS HT units, one next to the X2D and one on a blue shelf with a blue and green spool, near a printed MyzharBot nameplate" caption="Two of my three AMS HT units, and a MyzharBot nameplate" %}

If you plan a similar setup, keep two things in mind:

- to connect more than two AMS units to the X2D, you need a 4-in-1 PTFE adapter;
- soft TPU can't use the automatic feeding of the AMS. TPU 95A goes in through the bypass outlet of the AMS HT or from an external spool, while 90A and 85A need a top-mounted spool holder or the Bambu Lab TPU Feed Assist Module. Only the harder "TPU for AMS" loads like the other filaments, always on the main nozzle.

## A camera on the print head

I work with cameras every day, so this is one of my favorite features: the X2D has a **toolhead camera**, a 1600 × 1200 camera that moves with the print head and sees the nozzles and the plate up close.

Together with the live view camera in the chamber, it uses AI to check the job before and during the print:

- **before the print**, it looks for foreign objects on the plate and verifies that the plate is in the right position;
- **during the print**, it looks for spaghetti, filament clumps on the nozzle and jams in the purge chute, and pauses the job when it finds one of them.

A big ABS-GF part takes many hours, and I can't watch it all the time. If the printer notices a problem early, I save time and filament. For me this is what makes the X2D a reliable printer, almost a professional one.

I have one wish: today I can watch the live stream of the chamber camera, but not the one of the toolhead camera. I hope that at some point Bambu Lab will let us watch that too, because following a print from the point of view of the nozzle would be great.

## The smoke goes outside

ABS and ASA have a downside: they release fumes while printing, and I spend my working days in the same room as the printer. So I connected the exhaust fan of the X2D to a hose that takes the smoke out of MyzharLab, through a hole in the wall. With the heated chamber on, though, the fan [doesn't run during the print](https://www.cnckitchen.com/blog/bambu-lab-x2d-review-affordable-dual-nozzle-printing-with-a-catch){:target="_blank"}, to keep the heat inside. For these materials Bambu Lab suggests enabling the air purification at the end of the job, so that's when most of the smoke goes out.

The hole is not new: I made it for my Bambu Lab P1S. At that time I also designed the adapters to connect the hose, and I published them on MakerWorld: the [90° version](https://makerworld.com/en/models/156371-exhaust-hose-adapter-for-p1s-x1c-80-mm-90deg){:target="_blank"} is the one in the picture below, and you can find the others among my [3D printing projects](/projects/makerworld/). They were designed for the P1S and the X1C.

{% include figure popup=true image_path="/assets/images/projects/makerworld/exhaust-hose-adapter-for-p1s-x1c-80-mm-90deg/teaser.jpg" alt="A black 3D printed 90° adapter screwed to a wall, with a white flexible hose fixed by a metal clamp" caption="My 90° adapter with the exhaust hose" max_width="450px" %}

## Bambu Lab X2D features and specifications

So far I've talked about the features I care about most. Here is the full list, from the Bambu Lab [product page](https://bambulab.com/en/x2d){:target="_blank"} and [technical specifications](https://bambulab.com/en/x2d/specs){:target="_blank"}. These are the manufacturer's numbers, not my measurements.

### Printing

- **Mechanical nozzle switching**: a lever and a set of gears swap the two nozzles in a fraction of a second, without a dedicated motor for the switch. Bambu Lab tested it for over 1,000,000 switches.
- **Servo extruder** on the main nozzle: it corrects the extrusion pressure in real time, for smoother surfaces.
- **Flow Dynamics Calibration** on the main nozzle: it adapts to nozzle wear and slightly damp filament.
- **Active vibration compensation**, against ringing and ghosting at high speed.
- **Automatic hole and contour compensation**: it corrects the shrinkage of the material, so holes and edges fit better. It must be enabled in Bambu Studio, it needs selected Bambu Lab filaments and, for holes, it works only with vertical round ones.
- **Vision Encoder calibration**, to keep the motion accurate within 50 µm over the whole build volume. The Vision Encoder is an optional accessory, sold separately.
- **Dual-intake cooling**: fresh air from both sides of the chamber, for cleaner overhangs and bridges with low-temperature filaments like PLA.
- **Active chamber heating**, with a fan that spreads the heat evenly.
- **Tool-free nozzle change**, with 0.2, 0.4, 0.6 and 0.8 mm nozzles available. The two hotends are identical and interchangeable.
- **Optional high-flow hotends**, to print up to 30% faster.
- **Up to 25 colors** with the largest AMS setup: 4 AMS 2 Pro and 8 AMS HT (24 spools), plus an external spool.

### Monitoring and safety

- **AI monitoring with two cameras**, one for the live view and one [on the print head](#a-camera-on-the-print-head).
- **31 sensors**, including filament run-out, filament tangle and door sensors, and ten temperature sensors for nozzles, bed and chamber. With an AMS, the printer also measures the filament it uses.
- **Power loss recovery**, to resume a print after a blackout.

### Air filter, noise and updates

- **Three-stage air filter**: G3 pre-filter, H12 HEPA and activated carbon.
- **Chamber exhaust fan** on the back panel: it removes heat and fumes, and it can be connected to a hose, [as I did](#the-smoke-goes-outside).
- **UL 2904 certification** for low emissions, with Bambu Lab PLA Basic and PETG Basic.
- **Noise below 50 dB** in silent mode, thanks to motor noise canceling.
- **Long software support**: a major firmware update about every three months, with new features and bug fixes guaranteed until April 2031 and security patches until April 2033.

### Specifications

| Specification            | Bambu Lab X2D                                                                      |
| ------------------------ | ---------------------------------------------------------------------------------- |
| Build volume             | 256 × 256 × 260 mm (main nozzle); 235.5 × 256 × 256 mm (auxiliary or dual nozzle)  |
| Size and weight          | 392 × 406 × 478 mm, 16.25 kg, without the AMS                                      |
| Nozzles                  | Hardened steel, 0.4 mm included, up to 300 °C                                      |
| Extruder motors          | Permanent magnet synchronous motor (main), stepper motor (auxiliary)               |
| Heatbed                  | Up to 120 °C, with a textured PEI plate                                            |
| Heated chamber           | Up to 65 °C                                                                        |
| Max toolhead speed       | 1,000 mm/s                                                                         |
| Max acceleration         | 20,000 mm/s²                                                                       |
| Max hotend flow          | 40 mm³/s standard, 65 mm³/s with the optional high-flow hotend (ABS at 280 °C)     |
| Filaments, main nozzle   | PLA, PETG, ABS, ASA, TPU, PET, PA, PC, PVA, supports, carbon and glass fiber types |
| Cameras                  | Live view 1920 × 1080, toolhead 1600 × 1200                                        |
| Screen and storage       | 5-inch touchscreen, 1280 × 720; 8 GB of memory and a USB port                      |
| Connectivity             | Dual-band Wi-Fi, no Ethernet                                                       |
| Max power                | 1,600 W at 220 V, about 250 W when printing PLA                                    |
| Software                 | Bambu Studio on Windows, macOS and Linux; standard G-code from other slicers       |

Note the smaller width when the auxiliary nozzle is in use. I'll have to remember it for the largest parts of the robot, even if Bambu Studio clearly highlights this limit when I place the parts on the print bed.

## What's next

Now it's time to put the X2D to work. Its first serious job will be the black ABS-GF parts of the [next MyzharBot v5](/projects/myzharbot/myzharbot-v5/#the-next-tracks-maytronics-dolphin-2026), the version with the new Dolphin tracks. I'll share the results on the robot's page, where you can also find [all the printers I used to build it](/projects/myzharbot/myzharbot-v5/#the-printers-behind-v5), starting from my old Ender 3.
