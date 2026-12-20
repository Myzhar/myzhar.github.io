---
makerworld_key: model_198751
makerworld_id: 198751
title: "Test and calibration for brass threaded inserts"
last_modified_at: 2026-12-04 20:22:08 +01:00
description: "Find the right hole diameter for M2, M2.5 and M3 heat-set brass threaded inserts on your 3D printer and filament, with a step-by-step test procedure."
excerpt: "Find the right hole diameter for M2, M2.5 and M3 heat-set brass inserts on your printer and filament."
author: "Walter Lucetti"
date: 2024-02-22 22:59:58 +01:00
index: 3340
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/overlay.jpg
  teaser: /assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/teaser.jpg
  og_image_alt: "CAD model of a test plate with holes labelled 3.9 to 4.6 mm around two large circular openings"
  actions:
    - label: "<i class='fas fa-cube'></i> Download on MakerWorld"
      url: "https://makerworld.com/en/models/198751-test-and-calibration-for-brass-threaded-inserts"
      target: _blank
    - label: "<i class='fas fa-user-plus'></i> Follow me on MakerWorld"
      url: "https://makerworld.com/@myzhar"
      target: _blank
layout: single
classes: single

gallery_photos:
  - url: /assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/gallery-1.jpg
    image_path: /assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/gallery-1.jpg
    alt: "Green test piece with numbered holes and brass inserts resting on top"
  - url: /assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/gallery-2.jpg
    image_path: /assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/gallery-2.jpg
    alt: "Green test piece with brass inserts set in some of the holes"
  - url: /assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/gallery-3.jpg
    image_path: /assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/gallery-3.jpg
    alt: "Soldering station display set to 350 degrees"
  - url: /assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/gallery-4.jpg
    image_path: /assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/gallery-4.jpg
    alt: "Soldering iron tip pressing a brass insert into the green test piece"
categories:
  - "Projects"
tags:
  - "3D Printing"
  - "Calibration"
---
## Overview

A small test piece that tells you the right hole diameter for heat-set brass threaded inserts on your printer, with your filament.

Heat-set inserts are only as strong as the hole you melt them into. Too tight, and the insert cracks the surrounding plastic as it goes in; too loose, and it spins under load instead of biting into the walls once it cools. The right diameter depends on the insert, the filament and the printer, because real holes rarely come out exactly as designed once shrinkage and extrusion width are factored in. Printing this test once gives you a number you can use in all your designs, instead of discovering a wrong hole in a finished part.

## Design

Each test has eight labeled holes of increasing diameter. Versions are available for:

- **M2** brass threaded inserts
- **M2.5** brass threaded inserts
- **M3** brass threaded inserts

{% include figure popup=true image_path="/assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/inline-0.jpg" alt="Test pieces for M2, M2.5 and M3 brass inserts" %}

## How to use it

1. Place one insert on each of the eight holes and note which ones it drops into and which ones it doesn't. My M3 inserts, for example, did not go into the 3.9, 4.0 and 4.1 mm holes without heat.

    {% include figure popup=true image_path="/assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/inline-1.jpg" alt="Inserts placed on the test holes" %}

    {% include figure popup=true image_path="/assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/inline-2.jpg" alt="Inserts that do not enter the smaller holes without heat" %}

2. Heat your soldering iron to 300–350 °C.

    {% include figure popup=true image_path="/assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/inline-3.jpg" alt="Soldering iron used to set the inserts" %}

3. Press each insert into its hole with the tip of the iron, until its top surface is flush with the top of the test piece.

    {% include figure popup=true image_path="/assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/inline-4.jpg" alt="Pressing an insert into its hole" %}

4. Compare the results from the top and from the bottom. The bottom view shows how well the plastic flowed around the insert inside the hole, and helps you choose the ideal hole depth.

    {% include figure popup=true image_path="/assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/inline-5.jpg" alt="Top and bottom view of the set inserts" %}

5. Use the diameter that gave the best result in your designs. In my test with PLA and M3 inserts, the best hole was **4.1 mm**.

    {% include figure popup=true image_path="/assets/images/projects/makerworld/test-and-calibration-for-brass-threaded-inserts/inline-6.jpg" alt="Best result with M3 inserts in PLA: 4.1 mm" %}

## Tips for clean inserts

- **Let the heat do the work.** Rest the insert on the hole and press very lightly: the hot brass melts its way in. Pushing hard tilts the insert and pushes molten plastic out of the hole.
- **Keep it straight.** A dedicated insert tip for the soldering iron centers the insert and keeps it vertical much better than a standard conical tip.
- **Leave room for the plastic.** Design the hole a little deeper than the insert: the plastic displaced by the knurls needs somewhere to go, otherwise it piles up under the insert and lifts it.
- **Fix a tilted insert while it's hot.** If it goes in crooked, press it flush with a flat metal plate before the plastic cools.
- **Mind the plastic you use.** The softer and lower-melting the filament, the easier it is to overheat the hole; reduce the iron temperature or the dwell time if the plastic around the insert turns glossy and deformed.

## Print settings

- **Walls:** at least **three** around each insert, so it stays locked in place under load.
- **Material:** print the test in the same filament you will use for the final parts, since the best diameter changes with the material.

## Photos

{% include gallery id="gallery_photos" caption="Test and calibration for brass threaded inserts" %}

## Print profiles

{% include makerworld-profiles.html %}

## Download

The model is free to download and print, licensed under the Standard Digital File License.

[Download on MakerWorld](https://makerworld.com/en/models/198751-test-and-calibration-for-brass-threaded-inserts){: .btn .btn--info target="_blank"}

More of my designs are listed in the [3D Printing Projects](/projects/makerworld/) collection.
