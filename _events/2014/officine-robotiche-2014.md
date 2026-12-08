---
title: "Officine Robotiche 2014"
last_modified_at: 2026-12-05 13:26:02 +01:00
description: "The first Officine Robotiche in Rome, April 2014: a robotics meeting made by amateurs, where MyzharBot v2 was on show with many other robots."
excerpt: "The first edition of Officine Robotiche in Rome: a robotics meeting made by amateurs, with MyzharBot v2 among the robots on show."
author: "Walter Lucetti"
date: 2014-04-12 00:00:00 +02:00
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/projects/myzharbot/v2/20140412_105925.jpg
  teaser: /assets/images/projects/myzharbot/v2/20140412_105925.jpg
  og_image_alt: "Table in a bare room holding a tracked robot chassis, several small robots, a Rubik's cube and a robot arm"
layout: single
classes: single
breadcrumbs: false

gallery:
    - url: /assets/images/projects/myzharbot/v2/20140410_200139.jpg
      image_path: /assets/images/projects/myzharbot/v2/20140410_200139.jpg
      alt: "MyzharBot v2 packed in its travel case, two days before the event"
      title: "Packed and ready, 10 April 2014"
    - url: /assets/images/projects/myzharbot/v2/20140412_105925.jpg
      image_path: /assets/images/projects/myzharbot/v2/20140412_105925.jpg
      alt: "MyzharBot v2 on a long table with the other robots of the event"
      title: "MyzharBot v2 with the other robots on show"
    - url: /assets/images/projects/myzharbot/v2/or2014-robots-1.jpg
      image_path: /assets/images/projects/myzharbot/v2/or2014-robots-1.jpg
      alt: "A table full of robots at Officine Robotiche 2014, with blue wires sticking out of one of them"
      title: "The robots of the participants, 12 April 2014"
    - url: /assets/images/projects/myzharbot/v2/or2014-robots-2.jpg
      image_path: /assets/images/projects/myzharbot/v2/or2014-robots-2.jpg
      alt: "Another view of the table with the robots of Officine Robotiche 2014"
      title: "More robots on the table"
categories:
  - "Events"
tags:
  - "OpenCV"
  - "Mobile Robots"
---

On Saturday 12 and Sunday 13 April 2014, Rome hosted the first edition of **Officine Robotiche**, a robotics meeting organised by a small group of people who love robots and, with a few exceptions, do not work in robotics. I was there with [MyzharBot v2](/projects/myzharbot/myzharbot-v2/), together with a lot of other robots.

## A meeting made by amateurs

The nice thing about this event was exactly that: it was not organised by professionals, but by amateurs, and it was a complete success in terms of visitors.

- **Saturday** was dedicated to workshops, starting from the history of amateur robotics in Italy and getting to computer vision, OpenCV and ROS.
- **Sunday** was for the robots: they were on show for the visitors, and there were short mini-sumo competitions for children from 5 to 12 years old.

Many thanks to SPQwoRk and its FabLab for hosting us, and to ARRM for conceiving the event and getting it started.

## MyzharBot v2 at the time

The robot I brought to Rome was the result of more than a year of work on [MyzharBot v2](/projects/myzharbot/myzharbot-v2/):

- **Chassis**: laser-cut by the Vectorealism service, after a 3 mm and a 4 mm version; the final 5 mm black plastic chassis was ready in March 2014, one month before the event.
- **Brain**: a PandaBoard ES, a compact ARM-based Linux board, running Qt 5.2.1 and OpenCV 2.4.8 compiled directly on the board, after a long fight with cross-compilation.
- **Motor control**: the RoboController v2 board, based on a dsPIC33FJ128MC804, driving the two DC motors in real time with encoder feedback. Its firmware had run for more than one hour without a single reset, thanks in part to the tests Mauro Soligo ran on his own robot, WoodyBot.

## MyzharBot, just in time

MyzharBot arrived at the event just in time. On 7 April, five days before, it had finally moved again with its new software: Qt 5 and OpenCV running on the PandaBoard ES, remote control over WiFi from a notebook or an Android phone, and the video of the front webcam streamed to the remote GUI. Not the final step of the project, but the first one towards full autonomy. The whole story is on the [MyzharBot v2 page](/projects/myzharbot/myzharbot-v2/).

{% include figure popup=true image_path="/assets/images/projects/myzharbot/v2/20140412_105932.jpg" alt="MyzharBot v2 among the robots on show" caption="MyzharBot v2 among the robots of Officine Robotiche 2014" %}

It was an honour to take part in this first edition. Officine Robotiche became a regular event for me: I was back in [2015](/events/2015/officine-robotiche-2015/) and [2016](/events/2016/officine-robotiche-2016/), each time with a new version of the robot and a talk.

## Photos

{% include gallery caption="Officine Robotiche 2014 in Rome" %}
