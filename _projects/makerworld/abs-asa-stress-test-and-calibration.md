---
makerworld_key: model_187139
makerworld_id: 187139
title: "ABS ASA stress test and calibration"
last_modified_at: 2026-12-19 00:38:59 +01:00
description: "One 3D printing test to tune ASA and ABS: bed adhesion, flow, walls, overhangs, dimensional accuracy and layer adhesion, checked in a single print."
excerpt: "One test print to check bed adhesion, flow, walls, overhangs, dimensions and layer adhesion when tuning ASA, ABS and other filaments."
author: "Walter Lucetti"
date: 2024-02-15 12:32:28 +01:00
index: 3370
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/overlay.jpg
  teaser: /assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/teaser.jpg
  og_image_alt: "White 3D printed test tower with a sphere, square overhangs and a thin tube, on a dark textured bed"
  actions:
    - label: "<i class='fas fa-cube'></i> Download on MakerWorld"
      url: "https://makerworld.com/en/models/187139-abs-asa-stress-test-and-calibration"
      target: _blank
    - label: "<i class='fas fa-cube'></i> 3D Model on Onshape"
      url: "https://cad.onshape.com/documents/983ac572c575ad90eec56080/w/ad6133a1d5e53377ef56fd71/e/a11e37f7c28f171bd058486f?renderMode=0&uiState=65cdf8580bc2b577b9022890"
      target: _blank
    - label: "<i class='fas fa-user-plus'></i> Follow me on MakerWorld"
      url: "https://makerworld.com/@myzhar"
      target: _blank
layout: single
classes: single

gallery_photos:
  - url: /assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/gallery-1.jpg
    image_path: /assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/gallery-1.jpg
    alt: "Blue stress test print on the build plate: stacked square bases, a sphere, an angled cube and a stepped pillar"
  - url: /assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/gallery-2.jpg
    image_path: /assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/gallery-2.jpg
    alt: "White version of the stress test print inside the enclosed printer"
  - url: /assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/gallery-3.jpg
    image_path: /assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/gallery-3.jpg
    alt: "Blue stress test print on a cutting mat, showing the layered bases and the angled cube on the sphere"
  - url: /assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/gallery-4.jpg
    image_path: /assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/gallery-4.jpg
    alt: "Dark gray stress test print on the build plate inside the printer"
categories:
  - "Projects"
tags:
  - "3D Printing"
  - "Calibration"
---
## Overview

A single test print that checks bed adhesion, flow, wall quality, overhangs, small perimeters, dimensional accuracy and layer adhesion in one go. I designed it to tune my 3D printer for **ASA** and **ABS**, and it works just as well for other filaments. It is still the first thing I print whenever a new spool or a new printer needs dialing in.

<!-- markdownlint-disable-next-line MD036 -->
**Version history**

- *v2 (2024/02/25):* axis labels and a new overhang test on the top faces.
- *2024/11/27:* new print profile for **Bambu Lab ABS-GF**.

## What it tests

### Bed adhesion

The base is 80 mm wide and 3 mm high, with square corners. If the bottom plane tends to lift from the bed, raise the bed temperature and/or use glue.

{% include figure popup=true image_path="/assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/inline-0.jpg" alt="[ASA] Bed adhesion and quality of top surfaces" caption="[ASA] Bed adhesion and quality of top surfaces" %}

{% include figure popup=true image_path="/assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/inline-1.jpg" alt="[ABS] Bed adhesion and quality of top surfaces" caption="[ABS] Bed adhesion and quality of top surfaces" %}

### Flow and pressure advance

The large flat surfaces of the base and of the second level show the quality of the print and validate flow and pressure advance. If there is too little or too much material near the edges of a plane, run a [Flow Dynamics Calibration](https://wiki.bambulab.com/en/software/bambu-studio/calibration_pa){: target="_blank"} to find the right K value for the filament, then a [Flow Rate Calibration](https://wiki.bambulab.com/en/software/bambu-studio/calibration_flow_rate){: target="_blank"} to fix the flow ratio.

{% include figure popup=true image_path="/assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/inline-2.jpg" alt="Flow control along the X axis" caption="Flow control along the X axis" %}

{% include figure popup=true image_path="/assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/inline-3.jpg" alt="Flow control along the Y axis" caption="Flow control along the Y axis" %}

### Walls and overhangs

Five different wall types and sizes let you tune the outer wall speed. The bottom of the sphere and the 45° slopes on the top (v2) let you tune the overhang settings: cooling and speed.

{% include figure popup=true image_path="/assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/inline-4.jpg" alt="[ASA] Overhangs check result" caption="[ASA] Overhangs check result" %}

{% include figure popup=true image_path="/assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/inline-5.jpg" alt="Overhangs and different surfaces" caption="Overhangs and different surfaces" %}

{% include figure popup=true image_path="/assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/inline-6.jpg" alt="[ABS] Overhangs check result" caption="[ABS] Overhangs check result" %}

### Small perimeters

The two cylinders on top check the small perimeter settings.

{% include figure popup=true image_path="/assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/inline-7.jpg" alt="Small perimeters and hole" caption="Small perimeters and hole" %}

### Dimensional accuracy

Measure the printed part with a caliper and compare it with the nominal values:

| Feature                  | Nominal size |
| ------------------------ | -----------: |
| Base width               | 80 mm        |
| Second base width        | 50 mm        |
| Square column width      | 15 mm        |
| Sphere diameter          | 30 mm        |
| First cylinder diameter  | 10 mm        |
| Second cylinder diameter | 5 mm         |
| Hole diameter            | 3 mm         |
| Hole wall                | 1 mm         |

{% include figure popup=true image_path="/assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/inline-8.jpg" alt="Validating the precision" caption="Validating the precision" %}

### Belt tension

If the outer walls show wobbles, [check and fix the belt tension of your printer](https://wiki.bambulab.com/en/x1/maintenance/belt-tension){: target="_blank"}.

{% include figure popup=true image_path="/assets/images/projects/makerworld/abs-asa-stress-test-and-calibration/inline-9.jpg" alt="Wobbles on the outer walls (v1)" caption="Wobbles on the outer walls (v1)" %}

### Layer adhesion

Try to break the square column by hand. If you can't, temperature, infill and flow are well tuned.

## Why ABS and ASA need extra care

ABS and ASA are great materials for functional parts: tougher than PLA, and stable at much higher temperatures. ASA adds UV resistance, so it's the right choice for parts that live outdoors. Both, though, shrink a lot as they cool, and that is the root of most of their problems:

- **Warping**: the first layers cool and shrink while the upper ones are still hot, and the corners lift from the bed. A heated bed at the right temperature, a clean plate and, if needed, glue are the first defense; the square corners of the base are there exactly to show it.
- **Layer cracks**: if the air around the part is too cold, the upper layers shrink on top of the lower ones and split apart. An enclosed printer, with the chamber warmed up and little or no part cooling, solves most cases; the layer adhesion test of the square column checks it.
- **Fumes**: ABS and ASA release styrene and fine particles while printing. Print in a ventilated room or with a filtered enclosure, never in a closed bedroom.

## How to use it

1. Print the test with the profile for your material (see [Print profiles](#print-profiles)).
2. Go through the checks above from the bottom up: bed adhesion, flow, walls and overhangs, small perimeters, dimensions.
3. Change one setting at a time and print again until every check passes.
4. Finish with the layer adhesion test, since breaking the column destroys the part.

## Remix it

The model is parametric and public on [Onshape](https://cad.onshape.com/documents/983ac572c575ad90eec56080/w/ad6133a1d5e53377ef56fd71/e/a11e37f7c28f171bd058486f){: target="_blank"}: open it there to change the dimensions for your own use case instead of working from the mesh.

## Photos

{% include gallery id="gallery_photos" caption="ABS ASA stress test and calibration" %}

## Print profiles

{% include makerworld-profiles.html %}

## Download

The model is free to download and print, licensed under the Standard Digital File License.

[Download on MakerWorld](https://makerworld.com/en/models/187139-abs-asa-stress-test-and-calibration){: .btn .btn--info target="_blank"}

More of my designs are listed in the [3D Printing Projects](/projects/makerworld/) collection.
