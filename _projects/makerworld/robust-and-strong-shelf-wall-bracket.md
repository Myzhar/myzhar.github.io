---
makerworld_key: model_167734
makerworld_id: 167734
title: "Robust and Strong Shelf Wall Bracket"
last_modified_at: 2026-12-04 20:22:08 +01:00
description: "A parametric, load-bearing shelf bracket designed in Onshape, to print in PETG or ABS: design choices, recommended print settings and orientation."
excerpt: "A parametric, load-bearing shelf bracket designed in Onshape, to print in PETG or ABS."
author: "Walter Lucetti"
date: 2024-02-02 13:59:26 +01:00
index: 3410
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/projects/makerworld/robust-and-strong-shelf-wall-bracket/overlay.jpg
  teaser: /assets/images/projects/makerworld/robust-and-strong-shelf-wall-bracket/teaser.jpg
  og_image_alt: "Black 3D printed triangular bracket screwed to a white wall, supporting a wooden shelf with a blue edge"
  actions:
    - label: "<i class='fas fa-cube'></i> Download on MakerWorld"
      url: "https://makerworld.com/en/models/167734-robust-and-strong-shelf-wall-bracket"
      target: _blank
    - label: "<i class='fas fa-cube'></i> 3D Model on Onshape"
      url: "https://cad.onshape.com/documents/bb0ec6026aa3283789579720/w/3b839cfabf4cc2a9bb6891a5/e/0c4c269deac7ad7ca3b61af6"
      target: _blank
    - label: "<i class='fas fa-user-plus'></i> Follow me on MakerWorld"
      url: "https://makerworld.com/@myzhar"
      target: _blank
layout: single
classes: single

gallery_photos:
  - url: /assets/images/projects/makerworld/robust-and-strong-shelf-wall-bracket/gallery-1.jpg
    image_path: /assets/images/projects/makerworld/robust-and-strong-shelf-wall-bracket/gallery-1.jpg
    alt: "Black printed triangular shelf bracket standing on the printer build plate"
  - url: /assets/images/projects/makerworld/robust-and-strong-shelf-wall-bracket/gallery-2.jpg
    image_path: /assets/images/projects/makerworld/robust-and-strong-shelf-wall-bracket/gallery-2.jpg
    alt: "Onshape CAD model of the triangular shelf bracket with its screw holes"
  - url: /assets/images/projects/makerworld/robust-and-strong-shelf-wall-bracket/gallery-3.jpg
    image_path: /assets/images/projects/makerworld/robust-and-strong-shelf-wall-bracket/gallery-3.jpg
    alt: "The bracket lying on its side on the build plate in the slicer"
  - url: /assets/images/projects/makerworld/robust-and-strong-shelf-wall-bracket/gallery-4.jpg
    image_path: /assets/images/projects/makerworld/robust-and-strong-shelf-wall-bracket/gallery-4.jpg
    alt: "Two black brackets holding a green shelf with printed models on the wall"
categories:
  - "Projects"
tags:
  - "3D Printing"
---
## Overview

A load-bearing shelf bracket designed in [Onshape](https://www.onshape.com/en/){: target="_blank"}, strong enough for books, tools or monitor arms.

Most brackets you can buy are either thin stamped metal that bends under a real load, or bulky decorative pieces that were never meant to carry much weight. I wanted something in between: a bracket shaped for the actual load path, solid enough to trust, without looking like an industrial part bolted to a living room wall.

## Design

The model is parametric: variables in the Onshape project set the main dimensions, so you can size the bracket for your own shelf depth and wall before printing it. This matters for a load-bearing part, because a bracket with the wrong depth or angle will not hold up whatever material you use.

## How the load flows

A shelf bracket is a cantilever. The weight on the shelf creates a bending moment where the bracket meets the wall: the top of the bracket tries to pull away from the wall, while the bottom pushes against it. The diagonal of the triangle turns most of that bending into compression along the strut, which is the way plastic, and printed plastic in particular, carries load best.

Two practical consequences:

- **The top screws work in tension.** They are the ones that can be pulled out of the wall, so choose wall plugs rated for your wall type (concrete, brick or plasterboard) and for the load you expect. The strongest bracket is useless with the wrong anchors.
- **Print orientation matters.** A printed part is weakest between its layers. Printing the bracket lying on its side, as in the photos, keeps the layers running along the arms and the diagonal, so the bending stress never tries to split one layer from the next.

## Print settings

- **Material:** **PETG** or **ABS**. The design is also structurally sound in **PLA**, but PETG and ABS stay robust over time.
- **Walls:** at least 3.
- **Infill:** **Gyroid**, **Cubic** or **Adaptive Cubic**, 30% minimum. These patterns spread the load through the part better than a simple grid, which matters because the bracket is pulled and twisted at an angle, not only loaded straight down.
- **Outer wall speed:** 100 mm/s or lower for PETG and ABS, for a better outer surface.
- **Orientation:** as in the picture below.

{% include figure popup=true image_path="/assets/images/projects/makerworld/robust-and-strong-shelf-wall-bracket/inline-0.jpg" alt="Recommended orientation on the printer bed" caption="Recommended orientation on the printer bed" %}

## Safety note

This is a 3D-printed part: its strength depends on print settings, material and use. Test fit and load capacity before relying on it, especially above people or fragile objects. I'm not responsible for damage, injury or loss resulting from the use or misuse of this model.

## Remix it

The model is parametric and public on [Onshape](https://cad.onshape.com/documents/bb0ec6026aa3283789579720/w/3b839cfabf4cc2a9bb6891a5/e/0c4c269deac7ad7ca3b61af6){: target="_blank"}: open it there to change the dimensions for your own use case instead of working from the mesh.

## Photos

{% include gallery id="gallery_photos" caption="Robust and Strong Shelf Wall Bracket" %}

## Print profiles

{% include makerworld-profiles.html %}

## Download

The model is free to download and print, licensed under the Standard Digital File License.

[Download on MakerWorld](https://makerworld.com/en/models/167734-robust-and-strong-shelf-wall-bracket){: .btn .btn--info target="_blank"}

More of my designs are listed in the [3D Printing Projects](/projects/makerworld/) collection.
