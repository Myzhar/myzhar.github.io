---
makerworld_key: model_464717
makerworld_id: 464717
title: "Multi‑Material Interface Calibration & Test Tool"
last_modified_at: 2026-12-19 00:38:59 +01:00
description: "Dial in multi-material support interfaces in Bambu Studio, including PETG as a cheap support interface for PLA prints, with tested settings and flush volumes."
excerpt: "Dial in multi-material support interfaces, including PETG as a cheap support interface for PLA prints."
author: "Walter Lucetti"
date: 2024-05-15 12:26:46 +02:00
index: 3240
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/overlay.jpg
  teaser: /assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/teaser.jpg
  og_image_alt: "3D printer toolhead printing a white ribbed test part with a red section on a textured build plate"
  actions:
    - label: "<i class='fas fa-cube'></i> Download on MakerWorld"
      url: "https://makerworld.com/en/models/464717-multi-material-interface-calibration-test-tool"
      target: _blank
    - label: "<i class='fas fa-user-plus'></i> Follow me on MakerWorld"
      url: "https://makerworld.com/@myzhar"
      target: _blank
layout: single
classes: single

gallery_photos:
  - url: /assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/gallery-1.jpg
    image_path: /assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/gallery-1.jpg
    alt: "Test print with a red PETG grid interface on top of the white PLA support"
  - url: /assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/gallery-2.jpg
    image_path: /assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/gallery-2.jpg
    alt: "Front of the test print: white PLA supports with a thin red PETG interface line under each overhang"
  - url: /assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/gallery-3.jpg
    image_path: /assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/gallery-3.jpg
    alt: "White PLA test part after support removal, with clean surfaces under the overhang"
  - url: /assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/gallery-4.jpg
    image_path: /assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/gallery-4.jpg
    alt: "Close-up of the smooth underside of the PLA overhang after removing the PETG interface"
categories:
  - "Projects"
tags:
  - "3D Printing"
  - "Calibration"
---
## Overview

A test model to dial in multi-material support interfaces, so supports break away cleanly and leave a smooth surface on the final print. It works with the Bambu Lab [Support for PLA](https://store.bambulab.com/products/support-for-pla-new){: target="_blank"} and [Support for PA/PET](https://store.bambulab.com/collections/support/products/support-for-pa-pet){: target="_blank"} materials, and with a cheaper trick: **PETG as the support interface for PLA prints**.

PLA and PETG print at similar temperatures, but they bond poorly to each other. That weakness is exactly what you want in a support interface: the supports come off easily without damaging the PLA part.

{% include figure popup=true image_path="/assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/inline-0.jpg" alt="Multi-material interface test print" %}

I'm also testing the opposite combination, PLA as the interface for PETG parts, but I still need to solve some adhesion issues.

{% include figure popup=true image_path="/assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/inline-1.jpg" alt="Support interface after removal" %}

{% include figure popup=true image_path="/assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/inline-2.jpg" alt="Surface quality under the interface" %}

## Recommended settings

These are the best settings I found with **PLA** as the main material and **PETG** as the support interface (Bambu Studio names).

### Support

- **Type:** normal (auto)
- **Style:** Snug, for a clean contact surface

{% include figure popup=true image_path="/assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/inline-3.jpg" alt="Slicer support settings: support enabled, type normal (auto), style Snug, threshold angle 30 degrees" %}

### Filament

- **Support/raft base:** PLA. Use the same filament as the object, to reduce filament changes.
- **Support/raft interface:** PETG. This is the key setting: it selects the material of the layers between the object and the supports.

{% include figure popup=true image_path="/assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/inline-4.jpg" alt="Filament settings for supports" %}

### Advanced

| Setting                        | Value       | Why                                                                                                 |
| ------------------------------ | ----------- | --------------------------------------------------------------------------------------------------- |
| Support wall loops             | 0           | No walls around the supports                                                                        |
| Top Z distance                 | 0.1 mm      | With 0, the nozzle smears the contact layer onto the interface: rough surface and hard removal      |
| Bottom Z distance              | 0 mm        | Unlike the top, this can be 0                                                                       |
| Base pattern                   | Rectilinear | Easy removal                                                                                        |
| Base pattern spacing           | 2 mm        | Easy removal                                                                                        |
| Pattern angle                  | 0°          | Not critical                                                                                        |
| Top interface layers           | 2           | 1 is too thin to remove; 3 or more removes more easily but needs more filament swaps                |
| Bottom interface layers        | 2           | Same as the top                                                                                     |
| Interface pattern              | Grid        | Breaks away cleanly and leaves a smooth surface                                                     |
| Top interface spacing          | 0 mm        | Dense grid, smooth surface on the object                                                            |
| Normal support expansion       | 0.8 mm      | The interface stands further off the object, easier to remove                                       |
| Support/object XY distance     | 0.3 mm      | Clear gap between object and support                                                                |
| Support/object first layer gap | 0.3 mm      | Lower it to 0.1 mm to use the first support layer as a brim if you have first-layer adhesion issues |

{% include figure popup=true image_path="/assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/inline-5.jpg" alt="Smooth underside of the PLA overhang after removing the interface, printed with a 0.1 mm top Z distance" %}

{% include figure popup=true image_path="/assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/inline-6.jpg" alt="Support printed directly on the lower step of the white PLA test part, with 0 mm bottom Z distance" %}

{% include figure popup=true image_path="/assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/inline-7.jpg" alt="Red PETG grid interface printed on top of the white PLA support" %}

## Flushing volumes

Tune the **flushing volumes** for a clean filament switch with as little waste and printing time as possible. I estimated mine with [AMS Purge Calibration V2](https://makerworld.com/en/models/112380-ams-purge-calibration-v2){: target="_blank"} by [Ciuf_Ciuf](https://makerworld.com/en/@Ciuf_Ciuf){: target="_blank"}:

- **PLA → PETG:** 150
- **PETG → PLA:** 325

{% include figure popup=true image_path="/assets/images/projects/makerworld/multi-material-interface-calibration-test-tool/inline-8.jpg" alt="Flushing volumes for PLA and PETG" %}

## Photos

{% include gallery id="gallery_photos" caption="Multi‑Material Interface Calibration & Test Tool" %}

## Print profiles

{% include makerworld-profiles.html %}

## Download

The model is free to download and print, licensed under the MakerWorld Exclusive License.

[Download on MakerWorld](https://makerworld.com/en/models/464717-multi-material-interface-calibration-test-tool){: .btn .btn--info target="_blank"}

More of my designs are listed in the [3D Printing Projects](/projects/makerworld/) collection.
