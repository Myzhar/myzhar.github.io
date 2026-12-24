---
title: "Beyond Humanoids: Robots That Overcome Human Limits"
last_modified_at: 2026-12-24 02:18:58 +01:00
description: "Robots with six arms, 360° joints, wheels for feet and even jet engines, plus the main humanoid makers and AI chips from NVIDIA®, AMD and Qualcomm."
excerpt: "I don't like robots that copy humans; I love robots that overcome human limits: extra arms, wheels, jet engines. Plus the makers and the AI chips."
date: 2026-12-23 23:00:00 +01:00
author: "Walter Lucetti"
layout: single
classes: single
toc: true
breadcrumbs: false

sitemap: true
noindex: false

header:
  teaser: /assets/images/posts/2026/beyond-humanoids/spot-forest.jpg
  overlay_image: /assets/images/posts/2026/beyond-humanoids/spot-forest.jpg
  overlay_filter: "0.5"
  og_image_alt: "Yellow Boston Dynamics Spot, a four-legged robot, on a dirt path in a green forest"
  caption: "Photo: [Jonte](https://commons.wikimedia.org/wiki/File:Spot_by_Boston_Dynamics.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)"

gallery_robonaut:
  - url: /assets/images/posts/2026/beyond-humanoids/robonaut2-legs.jpg
    image_path: /assets/images/posts/2026/beyond-humanoids/robonaut2-legs.jpg
    alt: "White Robonaut 2 with a golden helmet and two long, flexible legs that end in grippers instead of feet"
    title: "Robonaut 2 with its climbing legs"
  - url: /assets/images/posts/2026/beyond-humanoids/robonaut2-centaur.jpg
    image_path: /assets/images/posts/2026/beyond-humanoids/robonaut2-centaur.jpg
    alt: "Robonaut 2 torso mounted on the four-wheeled Centaur 2 base, on rocky ground with a US flag"
    title: "Robonaut 2 on the Centaur 2 base"

gallery_head:
  - url: /assets/images/projects/myzharbot/v5/2025/myzharbot-head-cad-2025.jpg
    image_path: /assets/images/projects/myzharbot/v5/2025/myzharbot-head-cad-2025.jpg
    alt: "CAD model of the MyzharBot Head: ZED stereo cameras in front and rear, orange ZED mono cameras on the sides and a LiDAR in the center"
    title: "The CAD model of the MyzharBot Head"
  - url: /assets/images/projects/myzharbot/v5/2025/myzharbot-head-2025.jpg
    image_path: /assets/images/projects/myzharbot/v5/2025/myzharbot-head-2025.jpg
    alt: "The MyzharBot Head with four ZED cameras and a LiDAR, in front of a laptop that shows the four images and the point cloud in RViz"
    title: "The MyzharBot Head at work, October 2025"
gallery_makers:
  - url: /assets/images/posts/2026/beyond-humanoids/agibot-a3.jpg
    image_path: /assets/images/posts/2026/beyond-humanoids/agibot-a3.jpg
    alt: "White AgiBot A3 humanoid robot with a black face display, on the Web Summit stage"
    title: "AgiBot A3"
  - url: /assets/images/posts/2026/beyond-humanoids/unitree-g1.jpg
    image_path: /assets/images/posts/2026/beyond-humanoids/unitree-g1.jpg
    alt: "Gray Unitree G1 humanoid robot with a blue light ring around its face, walking on a carpet"
    title: "Unitree G1"
  - url: /assets/images/posts/2026/beyond-humanoids/tesla-optimus.jpg
    image_path: /assets/images/posts/2026/beyond-humanoids/tesla-optimus.jpg
    alt: "Black and white Tesla Optimus humanoid robot on a pedestal in a showroom, between two cars"
    title: "Tesla Optimus"
  - url: /assets/images/posts/2026/beyond-humanoids/xpeng-iron.jpg
    image_path: /assets/images/posts/2026/beyond-humanoids/xpeng-iron.jpg
    alt: "White XPeng IRON humanoid robot, with a very human silhouette, at a car show"
    title: "XPeng IRON"

categories:
  - "News"
pinned_tags:
  - "NVIDIA Jetson"
  - "Mobile Robots"
  - "Edge AI"
  - "Stereo Vision"
tags:
  - "NVIDIA Jetson"
  - "Edge AI"
  - "Mobile Robots"
  - "Stereo Vision"
---

2026 has been the year of humanoid robots, I can feel it every day in my work. Every week brings a new video of a robot walking, dancing, folding clothes or boxing, and the numbers are growing just as fast. According to [Counterpoint Research](https://counterpointresearch.com/en/insights/global-humanoid-robot-shipments-soar-nearly-300-percent-yoy-in-h1-2026){:target="_blank"}, more than 22,000 humanoid robots were shipped in the first half of 2026, nearly 300% more than a year earlier, and the forecast for the whole year is more than 50,000. These counts also include humanoids on wheels. About 97% of the shipments come from Chinese vendors, according to [Smart Analytics Global](https://smartanalyticsglobal.com/global-humanoid-robot-shipments-q3-2026-agibot-ubtech-unitree/){:target="_blank"}.

I've been building robots since 2012, and I have a personal opinion about this trend:

> **I don't like robots that copy humans; I love robots that overcome human limits.**

A robot that copies the human body doesn't add anything new. We already have two legs, two arms, two eyes and one thumb per hand, and we are quite good at using them. What excites me is a robot that adds something we don't have:

- a mobile base instead of legs;
- more than two arms, or arms that bend where ours can't;
- more than two eyes, for a 360° view;
- stereo vision that measures distances, not just perceives them;
- vision in the dark;
- joints that rotate a full 360°;
- an opposable thumb that works in two directions, or two opposable thumbs on one hand;
- hands designed for robots, not for human tools;
- feet that can grab like hands;
- knees that bend backward;
- legs that run faster than ours, or that have wheels instead of feet;
- even the ability to fly.

This is not an abstract idea for me: [MyzharBot](/projects/myzharbot/) has always rolled on tracks, from the [first version in 2012](/projects/myzharbot/myzharbot-v1/) to the [3D-printed track modules of v5](/projects/myzharbot/myzharbot-v5/). Here are some robots that follow the same philosophy. Some of them are Italian, and as an Italian I'm proud of them. After them, you will find the companies that make humanoids today, and the chips that give all these robots a brain.

## Robots that go beyond the human body

### A mobile base instead of legs

The Hello Robot **Stretch** is the perfect example of a robot designed for human homes without copying a human body. Its [design](https://arxiv.org/abs/2109.10892){:target="_blank"} is very simple: a small base with two motorized wheels, a mast, and a telescopic arm that slides up and down along it. [Stretch 3](https://hello-stretch3.com/stretch-3-product){:target="_blank"} weighs only 24.5 kg. The new [Stretch 4](https://hello-robot.com/stretch-4/){:target="_blank"}, [launched in May 2026](https://hello-robot.com/stretch-community-news-june-2026/){:target="_blank"}, has a base that can move in every direction, even sideways.

{% include figure popup=true max_width="700px" image_path="/assets/images/posts/2026/beyond-humanoids/stretch-re1.jpg" alt="Hello Robot Stretch RE1, a slim mast on a small wheeled base, hands a red cup to a man reading a book on a chair" caption="Stretch RE1, the first generation of the robot. Image: [Kemp et al.](https://arxiv.org/abs/2109.10892), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)" %}

In Italy there is **ALTER-EGO**: a human-like upper body with soft hands on a self-balancing two-wheeled base. It was [created in 2017](https://softbots.iit.it/service-robots){:target="_blank"} by the SoftBots Lab of the Istituto Italiano di Tecnologia (IIT) and the **"E. Piaggio" Research Center of the University of Pisa**, a place I know well: I held a research fellowship there in 2005. ALTER-EGO can work autonomously or be piloted remotely as an avatar, and it is now at the center of a [pilot clinical study at IRCCS Maugeri in Milan](https://www.unipi.it/en/news/alter-ego-bring-robotics-into-hospital-wards/){:target="_blank"}, to study how it can help the clinical staff care for patients with ALS.

Its hands are **Pisa/IIT SoftHands**, and the same research gave birth to the Italian company [qbrobotics](https://qbrobotics.com/company-team/){:target="_blank"}, a spin-off of the University of Pisa and IIT.

{% include figure popup=true max_width="350px" image_path="/assets/images/posts/2026/beyond-humanoids/alter-ego.jpg" alt="ALTER-EGO robot: blue and black upper body with two arms, gloved soft hands and a ZED stereo camera as its head, on two large wheels" caption="ALTER-EGO. Photo: [Centro di Ricerca \"Enrico Piaggio\", University of Pisa](https://commons.wikimedia.org/wiki/File:EGO.png), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)" %}

Italian industry made the same choice. [RoBee](https://oversonicrobotics.com/robee-r/){:target="_blank"} by **Oversonic Robotics** has a head, a torso and two arms like us, but it rolls on a mobile base, and it can change its height from 165 to 199 cm. It already has a job: at the end of 2025 STMicroelectronics put its first RoBee to work in its [plant in Malta](https://www.automazionenews.it/oversonic-robotics-firma-un-accordo-con-stmicroelectronics-per-i-robot-umanoidi/){:target="_blank"}, and in June 2026 STMicroelectronics also [became a shareholder](https://www.gazzettadimilano.it/economia/nuove-tecnologie/stmicroelectronics-entra-in-oversonic-robotics/){:target="_blank"} of the company.

{% include figure popup=true max_width="700px" image_path="/assets/images/posts/2026/beyond-humanoids/robee.jpg" alt="Upper body of the Oversonic RoBee R robot at a trade show: human-like face, a ZED camera on the forehead, a screen on the chest and metal arms" caption="RoBee R at Web Summit 2026. Photo: [Runawaymo / WikiPortraits](https://commons.wikimedia.org/wiki/File:Oversonic_Robotics_RoBee_R_at_2026_Web_Summit.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)" %}

The Chinese [W-Bot](https://humanoid.guide/product/w-bot/){:target="_blank"} by Yue Quan Bionics mixes the two ideas: hips, knees and ankles like ours fold on top of a small wheeled base, so it can work from the floor up to 2.2 m, even in a narrow aisle.

### More than two arms

In December 2025 the Chinese group Midea unveiled [MIRO U](https://www.humanoidsdaily.com/news/midea-s-super-humanoid-miro-u-has-six-arms-and-wheels-challenges-1-1-human-mimicry){:target="_blank"}, a factory robot with a human-like head and torso, a wheeled base and **six arms**. Midea says that its core value is to move beyond the imitation of the human shape, and I couldn't agree more: why stop at two arms if the job needs six?

Midea is not alone. The [SageMan](https://en.sage-modi.com/ProductSeries/info.aspx?itemid=1322&lcid=15){:target="_blank"} by iSAGEBOT, a company from Shanghai, has a humanoid torso with **four arms** on a wheeled base, six vision modules, and 52 degrees of freedom. The arms are symmetrical, so they can work all around the body, and the torso moves up and down. In 2026 the company also launched a [six-arm version](https://www.youtube.com/watch?v=3Andh3R2oEg){:target="_blank"} for tight assembly cells, where each arm has its own workspace. I like the title of the SageMan video even more than the robot: "We are not Copying Humans. We are Evolving Robot."

{% include video id="Vc0lZkEvUMY" provider="youtube" title="iSAGEBOT | We are not Copying Humans. We are Evolving Robot." %}

### Arms that bend where ours can't

Our arm has two long sections and seven degrees of freedom, from the shoulder to the wrist. A robot can have more. The humanoid [ARMAR-7](https://src.stanford.edu/demo/armar){:target="_blank"}, built at the Karlsruhe Institute of Technology in Germany, has eight in each arm. One extra joint seems like a small thing, but it gives the robot more ways to reach the same point, for example around an obstacle.

The number of joints is not everything: the shape matters too. The [Bimanual](https://svayarobotics.com/product/){:target="_blank"} robot by the Indian company Svaya Robotics has seven joints per arm, like us, but its arms are divided into three sections instead of two, and its whole body can rotate by 360°.

My favorite is the [KR1](https://humanoid.guide/product/kinisi-kr1/){:target="_blank"} by Kinisi Robotics, a company that [Bear Robotics agreed to buy](https://www.bearrobotics.ai/blog/bear-robotics-to-acquire-kinisi-robotics){:target="_blank"} in June 2026. Its "spine" is a robot arm too: it starts from a wheeled base and carries the head and the other two arms, so the whole body can bend, stretch and fold down. No human back can do that:

{% include video id="0HB-AFV97BA" provider="youtube" title="Kinisi - Versatile Robots for Real World Deployments" %}

### More than two eyes, and 360° vision

Boston Dynamics [Spot](https://bostondynamics.com/products/spot/){:target="_blank"} has [five pairs of stereo cameras](https://dev.bostondynamics.com/docs/concepts/about_spot){:target="_blank"}, for a 360° view of its surroundings up to about 4 m. Spot can see what's behind it without turning around: something we humans simply cannot do.

{% include figure popup=true max_width="500px" image_path="/assets/images/posts/2026/beyond-humanoids/spot-milan.jpg" alt="Side view of the yellow and black Boston Dynamics Spot quadruped robot walking on a platform" caption="Spot at the Milano Monza Open-Air Motor Show 2022. Photo: [Saggittarius A](https://commons.wikimedia.org/wiki/File:Boston_Dynamics_Spot_in_Milan.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)" %}

### Stereo vision that measures

Here the difference is not the number of eyes, but what they can do. We have stereo vision too: two eyes see the same scene from two points, and the difference between the two images gives the depth. But we only *perceive* the distance: we know that the cup is closer than the bottle, not that it is 62 cm away. A calibrated stereo camera *measures* it, many times per second, for most of the pixels of a well-lit scene with enough texture. It's not magic: a white wall, a window or a dark room can still fool it, and the error grows with the distance.

And a robot is not limited by the size of a head. Our eyes are about 6 cm apart, and we can't change that. On a robot we choose the distance between the two cameras, called the baseline: short to grab an object close to the hand, wide to measure an obstacle far away, or both on the same machine. I work with stereo cameras and 3D LiDARs, so I'm biased, but to me stereo vision is one of the most important senses for a robot that shares its space with us.

I learned the hard way that it is not easy. On [MyzharBot v2](/projects/myzharbot/myzharbot-v2/) I tried to build a stereo camera with two webcams, and I was too optimistic. With a real stereo camera and a Jetson to process its images, [MyzharBot v4](/projects/myzharbot/myzharbot-v4/) was designed to navigate outdoors, even if its mechanical problems stopped it before its vision could.

[MyzharBot v5](/projects/myzharbot/myzharbot-v5/) goes further, with a head that no human has. The [MyzharBot Head](/projects/myzharbot/myzharbot-v5/#the-myzharbot-head-four-cameras-for-a-360-view) can mount four cameras, for a 360° view around the robot:

- **Front**: a stereo camera
- **Rear**: a stereo camera
- **Left**: a stereo or a mono camera
- **Right**: a stereo or a mono camera

In these pictures the side cameras are mono, and a LiDAR sits in the center.

{% include gallery id="gallery_head" layout="half" caption="The MyzharBot Head: the CAD model, and the real one in October 2025, with its four images and the point cloud in RViz" %}

Other robots in this article use stereo vision too: Spot, ALTER-EGO and SAFFiR, which comes next.

### Vision in the dark

We need light to see, and so does a normal camera. But a robot can have other senses: a LiDAR brings its own light (but smoke and fog can still stop it), and a [thermal camera](/tutorials/electronics/flir-lepton-on-jetson/) sees the heat of things.

The best example I know is a humanoid: **SAFFiR**, the Shipboard Autonomous Firefighting Robot, developed at Virginia Tech for the US Navy. Its stereo thermal cameras can [see through smoke](https://www.archive.vtmag.vt.edu/spring15/firefighter-humanoid-robot.html){:target="_blank"}, where a sailor is blind, and a laser scanner maps the space around it. In [November 2014](https://www.onr.navy.mil/media-center/news-releases/making-sailors-saffir-navy-unveils-firefighting-robot-prototype-naval){:target="_blank"}, on board a decommissioned ship and directed by researchers at a console, it used thermal imaging to find overheated equipment and put out a small fire with a hose.

{% include figure popup=true max_width="700px" image_path="/assets/images/posts/2026/beyond-humanoids/saffir.jpg" alt="SAFFiR, a bare-metal humanoid robot with cameras and a laser scanner as its head, walking in a dark and burnt ship compartment" caption="SAFFiR on board the ex-USS Shadwell in 2014. Photo: [John F. Williams, U.S. Navy](https://www.dvidshub.net/image/1751759/making-sailors-saffir-navy-unveils-firefighting-robot-prototype-naval-tech-expo), public domain" %}

{% include video id="K4OtS534oYU" provider="youtube" title="Shipboard Autonomous Firefighting Robot - SAFFiR" %}

Today these sensors are on robots you can buy: the [Unitree G1](https://www.unitree.com/g1/){:target="_blank"} has a 3D LiDAR, and Spot can carry a [thermal camera](https://bostondynamics.com/solutions/inspection/thermal/){:target="_blank"} to find a hot motor before it fails.

And some robots can walk without seeing at all: in Korea, the KAIST humanoid v0.7 can cross ground covered with debris [without using any visual sensor](https://www.humanoidsdaily.com/news/kaist-humanoid-v0-7-high-speed-locomotion-and-the-moonwalk-of-technical-independence){:target="_blank"}, only by feeling its own body.

### Joints that rotate 360°

Our joints stop after a certain angle; a motor doesn't have to. The electric [Atlas](https://bostondynamics.com/products/atlas/){:target="_blank"} by Boston Dynamics has 56 degrees of freedom (independent movements), and, according to its owner Hyundai, [most of its joints can rotate fully](https://www.hyundai.com/worldwide/en/newsroom/detail/0000001099){:target="_blank"}, so it can turn around without walking around. When the electric version was announced in 2024, the company wrote that Atlas would move ["in ways that exceed human capabilities"](https://bostondynamics.com/blog/electric-new-era-for-atlas/){:target="_blank"}. If a robot must look like a human, this is how I like it: with something we don't have.

{% include figure popup=true max_width="400px" image_path="/assets/images/posts/2026/beyond-humanoids/atlas.jpg" alt="Blue and black electric Atlas humanoid robot with a ring light as its face, on display in front of a giant picture of itself" caption="Atlas at Hyundai Motorstudio Goyang, Korea, in 2026. Photo: [Damian B Oh](https://commons.wikimedia.org/wiki/File:Boston_Dynamics_Atlas_(1).jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)" %}

Watch how the 2024 prototype gets up from the floor in the official video: the legs fold over the body in a way that would break our hips, and then the head turns by 180° and the rest of the body follows.

{% include video id="29ECwExc-_M" provider="youtube" title="All New Atlas | Boston Dynamics" %}

### Two opposable thumbs on one hand

Researchers at [EPFL in Lausanne](https://actu.epfl.ch/news/reversible-detachable-robotic-hand-redefines-dex-2/){:target="_blank"} built a reversible robotic hand with up to six identical fingers. Fingers on opposite sides of the hand can work as [two thumbs](https://www.nature.com/articles/s41467-025-67675-8){:target="_blank"}, and the palm and the back of the hand are interchangeable, so it can grasp in both directions. It can even detach from its arm and crawl, spider-like, to grab objects out of the arm's reach.

{% include figure popup=true max_width="700px" image_path="/assets/images/posts/2026/beyond-humanoids/epfl-reversible-hand.jpg" alt="EPFL robotic hand attached to a robot arm: a round white palm with black fingers all around, standing on its fingertips and holding two small blocks" caption="The reversible hand of EPFL. Photo: [LASA/CREATE/EPFL](https://actu.epfl.ch/news/reversible-detachable-robotic-hand-redefines-dex-2/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)" %}

{% include video id="5WtqwaqAKJ4" provider="youtube" title="Reversible, detachable robotic hand redefines dexterity" %}

### Hands made for robots, not for our tools

Look at this [list of robotic hands](https://humanoid.guide/hands/){:target="_blank"}: most of them have five fingers, like ours. The main reason is simple: the robot must use objects and tools made for humans. A hand like ours can also learn more easily from human demonstrations. I understand it, because the world is full of human tools. But to me this is the real problem. Engineers copy the limits of our hand to use tools designed around those limits. I would do the opposite: **design a better hand, and better tools to go with it**. A robot doesn't even need to hold a screwdriver: the screwdriver can become part of the robot, as industrial arms with tool changers have done for decades.

This is not a new idea. In 1993 Barrett Technology, a spin-off of the MIT Artificial Intelligence Laboratory, launched the first [BarrettHand](https://barrett.com/barretthand){:target="_blank"} together with NASA's Johnson Space Center. It has only three fingers: the central one is fixed, while the other two rotate up to 180° around the palm, so the same hand can grasp like a claw, pinch with two opposed fingers or hold an object with the fingers side by side. Thanks to a clever clutch, the TorqueSwitch, only four motors drive eight joints, and the hand changes its grasp in half a second instead of stopping for a tool change. More than thirty years later, the [BH8 series](https://barrett.com/barretthand){:target="_blank"} is still on sale, and it has its own page in the [ROS robots catalog](https://robots.ros.org/barrett-hand/){:target="_blank"}. Here it reshapes its grasp, and the TorqueSwitch at work:

{% include video id="a6oZI8MYMjo" provider="youtube" title="BarrettHand TorqueSwitch" %}

I met the BarrettHand during my last years of study at the University, and it triggered in me the idea that robotics must not imitate humans, but improve on them. That idea has stayed with me ever since, and it's the reason for this article.

Today, other designers follow the same path. The [UDH-3-7](https://en.dh-robotics.com/15259.html){:target="_blank"} by the Chinese company DH-Robotics has only three fingers, but its thumb swings by 180°, so it can work against the other two fingers or next to them. DH-Robotics says that it weighs 900 g and lifts up to 15 kg. Here it picks objects of every kind from a box:

{% include video id="sJlMrCwYJKw" provider="youtube" title="DH-Robotics UDH-3-7 Three-Finger Dexterous Hand: Unstructured Bin-Picking Demo" %}

The craziest idea is [Handroid](https://arxiv.org/abs/2607.16187){:target="_blank"}, by the University of North Carolina at Chapel Hill and Stanford University: a five-finger hand that turns into a small humanoid, 33 cm tall. The fingers become the head, the arms and the legs, and the small robot walks away. Yes, it copies us twice, but no human hand can do that.

### Feet that work as hands

In orbit nobody walks: feet are only good for holding on to something. So why not make them grab? In 2014 NASA sent a pair of [climbing legs](https://www.nasa.gov/image-article/climbing-legs-robonaut-2-headed-international-space-station/){:target="_blank"} to its humanoid **Robonaut 2** on the International Space Station. Each leg has seven joints and a gripper instead of a foot, to hold on to handrails and sockets, and the fully extended leg span is nine feet (2.7 m). The story had no happy ending: [electrical problems](https://www.collectspace.com/news/news-102424a-robonaut-2-r2-humanoid-smithsonian-display.html){:target="_blank"} started after the upgrade, and the robot came back to Earth in 2018. I still love the idea, and in this video you can see the legs move:

{% include video id="12iayXdNTdM" provider="youtube" title="Robonaut Legs In Motion" %}

And when there is ground to drive on, the legs can go. On Earth, NASA mounted a twin torso on Centaur 2, a base with four wheels: one design, and a different body for each job.

{% include gallery id="gallery_robonaut" layout="half" caption="Robonaut 2 with its climbing legs ([NASA/Bill Stafford](https://commons.wikimedia.org/wiki/File:R2_climb_legs_demo.jpg)) and on the Centaur 2 base ([NASA](https://commons.wikimedia.org/wiki/File:Robonaut_2_on_Centaur_2.jpg)). Photos in the public domain" %}

### Knees that bend backward

Even our knees can be improved. The [RAISE-A1](https://humanoid.guide/product/raise-a1/){:target="_blank"}, the first humanoid of the Chinese company AgiBot, was presented in 2023 with a "reverse knee": its legs bend in the opposite direction from ours. The company's co-founder Peng Zhihui explained that the goal was [more flexibility](https://mp.ofweek.com/ai/a756714431457){:target="_blank"}, and added a sentence that could be the subtitle of this article: we want it to work, not simply to imitate people.

### Legs that run faster than ours

Two legs are a copy of ours, but nobody said that they must have our limits. In April 2026, at the half marathon for humanoid robots in Beijing, the winner was [Lightning](https://www.humanoidsdaily.com/news/beijing-humanoid-half-marathon-honor-sweeps-podium-as-robots-shatter-human-world-record){:target="_blank"}, made by the phone maker HONOR. It ran the 21 km on its own, without a remote control, in 50 minutes and 26 seconds. The human record was 57:20 on that day, and it is [56:51](https://worldathletics.org/news/report/world-half-marathon-record-buenos-aires-2026-yomif-kejelcha){:target="_blank"} now. It's not a fair race, because a motor doesn't get tired, but the limit is behind us. A remote-controlled Lightning was even faster, at 48:19, but the rules multiply the time by 1.2 if there is a remote control. One year earlier, the best robot needed 2 hours and 40 minutes.

In August, Unitree previewed a robot with a modest name, **Superman**. Unitree says that it reaches a peak of 12.66 m/s and jumps 2 m high from a standstill. Usain Bolt averaged 12.42 m/s over the fastest 20 m of his 100 m record. Be careful: [nobody has verified these numbers independently](https://humanoid.guide/welcome-superman/){:target="_blank"}, and Superman has no hands. But the video is impressive:

{% include video id="O7OkiZfIlS4" provider="youtube" title="Unitree New Robot Preview: “Superman” Breaking the Limits of Humanity" %}

### Legs with wheels instead of feet

**CENTAURO** was designed and built at IIT in Genoa by the [Humanoids and Human Centered Mechatronics Lab](https://hhcm.iit.it/robots){:target="_blank"} led by Nikos Tsagarakis. It is a centaur: an upper body with two seven-joint arms on top of [four articulated legs that end in 360° steerable wheels](https://arxiv.org/abs/1809.06802){:target="_blank"}. It drives in any direction on flat ground and steps over obstacles when the wheels are not enough, which is exactly what you need in a disaster area.

{% include figure popup=true max_width="600px" image_path="/assets/images/posts/2026/beyond-humanoids/centauro.jpg" alt="CENTAURO robot in a lab: a two-armed upper body on four articulated legs, each ending in a wheel, with coordinate axes drawn on the floor" caption="CENTAURO in the lab. Image: [Zhao et al., Frontiers in Robotics and AI, 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9465384/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)" %}

Today you can buy this concept: the [Unitree B2-W](https://www.unitree.com/b2-w/){:target="_blank"} is a quadruped with wheels instead of feet, and it handles stairs and rough terrain too.

{% include video id="X2UxtKLZnNo" provider="youtube" title="Unitree B2-W Talent Awakening!" %}

Two legs are enough if they have wheels. In March 2026 the RAI Institute, founded by Marc Raibert, who also founded Boston Dynamics, presented [Roadrunner](https://rai-inst.com/resources/videos/meet-roadrunner-a-bipedal-wheeled-robot-for-multi-modal-locomotion/){:target="_blank"}, a prototype of about 15 kg. It drives with the wheels side by side or one behind the other, like a bicycle, and it can also take steps. Its knees bend forward or backward, and it can even balance on a single wheel:

{% include video id="9kae-UAME1U" provider="youtube" title="Meet Roadrunner: A Bipedal, Wheeled Robot for Multi-Modal Locomotion | RAI Institute" %}

Even Atlas tried it. In November 2026 Boston Dynamics [replaced its feet with scooter wheels](https://bostondynamics.com/blog/atlas-on-a-roll/){:target="_blank"}, fixed to the ankle motors with an adapter. It is a research testbed, not a product, but it slides sideways and does a 360° jump:

{% include video id="NL65Awuv8gU" provider="youtube" title="Atlas on a Roll | Classical Motor Controls and Whole-Body RL | Boston Dynamics" %}

Wheels are good for sport too. Toyota's basketball robot [CUE7](https://interestingengineering.com/ai-robotics/toyota-cue7-basketball-robot){:target="_blank"} has two legs that end in wheels, and it keeps its balance on them while it dribbles and shoots. Its ancestors are already in Guinness World Records: [2,020 free throws in a row](https://toyotatimes.jp/en/newscast/188.html){:target="_blank"} in 2019, and a shot from 24.55 m in 2024. This is the debut of CUE7 in April 2026, during a home game of the Alvark Tokyo team:

{% include video id="N2jUcdTBeIY" provider="youtube" title="CUE7 Debuts! AI Basketball Robot with Improved Athletic Performance | ALVARK TOKYO" %}

And if you can't choose between two and four wheels, there is the shapeshifter: [GoMate](https://drivesncontrols.com/shapeshifting-humanoid-robots-head-for-production-lines/){:target="_blank"}, unveiled in December 2024 by the Chinese car maker GAC. On four wheels it is 1.4 m tall and, according to GAC, it can climb stairs and slopes; then it stands up on two wheels, 1.75 m tall, and takes up less space. The newer [GoMate Mini](https://humanoid.guide/product/gomate-mini/){:target="_blank"}, shown in 2026, has a third trick: it folds up to carry loads. Humanoid.guide reports that almost 50 of them already work in four Chinese cities, on patrols, guided tours and car production lines. Here is the presentation of the full-size GoMate:

{% include video id="LIfXrjzm0AA" provider="youtube" title="GAC Group introduces humanoid robot 'GoMate'" %}

With [TRON 2](https://www.humanoidsdaily.com/news/limx-dynamics-launches-tron-2-a-modular-shapeshifter-for-embodied-ai-research){:target="_blank"} by LimX Dynamics you choose the body for the job: the same robot can have two arms, two legs with feet or two legs with wheels. You just swap the limbs.

### A humanoid robot that flies

The last robot of this part starts from one that does copy us. [iCub](https://icub.iit.it/products/icub-robot){:target="_blank"} is probably the most famous Italian humanoid: 104 cm tall, the size of a five-year-old child, developed by IIT for research on embodied AI. It copies us for a reason I respect: it was born to study how intelligence grows through a body. It is also open source, and more than 40 units have been built for laboratories around the world.

{% include figure popup=true max_width="700px" image_path="/assets/images/posts/2026/beyond-humanoids/icub.jpg" alt="iCub, a child-like humanoid robot with a white face and big eyes, opening its arms in the IIT lab where it is built" caption="iCub in its production lab at IIT, Genoa. Photo: [Piero Cruciatti, © European Union, 2026](https://commons.wikimedia.org/wiki/File:P058324-119830.jpg), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)" %}

Then IIT added something new, and a lot of it. In June 2025, the Artificial and Mechanical Intelligence Lab led by Daniele Pucci demonstrated the [first flight of iRonCub3](https://opentalk.iit.it/en/iit-demonstrates-that-a-humanoid-robot-can-fly/){:target="_blank"}, which IIT calls the world's first jet-powered flying humanoid robot. It is based on the latest generation of iCub, and four jet engines, two on the arms and two on a jetpack, lifted it about 50 cm off the ground. We can walk and grasp, but we can't take off: this is a humanoid that really overcomes a human limit.

{% include figure popup=true max_width="700px" image_path="/assets/images/posts/2026/beyond-humanoids/ironcub3-cad.jpg" alt="CAD model of the iRonCub humanoid robot with four jet engines, surrounded by different versions of its engines, joints and feet" caption="The CAD model of iRonCub with its four jet engines, and some of the variants studied by the researchers. Image: [Vanteddu et al., IIT](https://arxiv.org/abs/2509.14935), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)" %}

And this is the takeoff, filmed by the IIT team:

{% include video id="t1bNHoT4D5Q" provider="youtube" title="iRonCub3: First Liftoff of a Jet-Powered Humanoid Robot" %}

## Humanoid robot companies to know in 2026

Whether I like them or not, humanoids are where most of the money goes today. These are the main companies. When one of their robots does something better than us, I point it out.

### China

- **[AgiBot](https://www.generationrobots.com/en/404469-agibot-g2-wheeled-humanoid-robot.html){:target="_blank"}**: number one by shipments, with 43% of the market in the first half of 2026 according to Counterpoint. Its G2 model has an omnidirectional wheeled base.
- **[Unitree](https://www.unitree.com/g1/){:target="_blank"}**: number two in the same ranking, and the company that made humanoids affordable. The G1 starts at $13,500 and the small [R1](https://www.unitree.com/R1){:target="_blank"} at $4,900 (AIR version), taxes and shipping excluded.
- **[Galbot](https://www.prnewswire.com/news-releases/galbot-s1-breaks-industry-load-limits-with-50kg-heavy-duty-capacity-302665348.html){:target="_blank"}**: number three in the same period. According to the company, its wheeled S1 already works on the production lines of the battery maker CATL.
- **[UBTECH](https://www.ubtrobot.com/en/humanoid/products/walker-s2){:target="_blank"}**: number two in the third quarter, [according to Smart Analytics Global](https://smartanalyticsglobal.com/global-humanoid-robot-shipments-q3-2026-agibot-ubtech-unitree/){:target="_blank"}. According to the company, the Walker S2 replaces its own battery in less than 3 minutes and turns its waist by 162° to each side.
- **[XPeng](https://www.xpeng.com/pressroom/news/01a03797fccda01e0de68a02a256006a){:target="_blank"}**: a car maker that designs the IRON humanoid and also its AI chips (more on this below). Commercial deliveries are planned for 2027.

### Korea

- **[Rainbow Robotics](https://rainbowrobotics.github.io/rby1-dev/){:target="_blank"}**: the RB-Y1 puts two seven-joint arms on a [wheeled base](https://blog.robozaps.com/b/rainbow-robotics-rb-y1-review){:target="_blank"}. The company was founded by KAIST researchers, and [Samsung is its largest shareholder](https://mbiz.heraldcorp.com/article/10846054){:target="_blank"}, with 35%.
- **[LG](https://interestingengineering.com/ai-robotics/lg-demo-household-humanoid-robot){:target="_blank"}**: CLOiD, shown at CES 2026, is a home robot with a head, two arms and a wheeled base. LG showed it folding laundry and controlling other LG appliances. It is not on sale yet.
- **[ROBOTIS](https://ai.robotis.com/ai_worker/introduction_ai_worker.html){:target="_blank"}**: the AI Worker is an open-source semi-humanoid with an NVIDIA® Jetson AGX Orin inside. Its [mobile version](https://ai.robotis.com/ai_worker/hardware_ai_worker.html){:target="_blank"} has wheels that steer independently, so it moves in every direction.
- **[WIRobotics](https://finance.yahoo.com/technology/ai/articles/wirobotics-debut-allex-02-mobile-170000006.html){:target="_blank"}**: ALLEX-02 will be shown for the first time at CES 2027, on wheels and with hands that feel the force they apply.

### USA

- **Boston Dynamics** (owned by Korea's Hyundai): Atlas, see above. It also replaces its own battery.
- **[Figure](https://www.figure.ai/news/introducing-figure-03){:target="_blank"}**: Figure 03 has a camera in the palm of each hand and recharges wirelessly through its feet.
- **Tesla**: Optimus is probably the most famous copy of a human, but its third version [has not been shown yet](https://finance.yahoo.com/markets/stocks/article/teslas-optimus-v3-robot-is-8-months-late-and-musk-still-isnt-saying-when-well-see-it-170918981.html){:target="_blank"}.
- **[Agility Robotics](https://www.agilityrobotics.com/content/digit-moves-over-100k-totes){:target="_blank"}**: Digit has moved more than 100,000 totes (the plastic boxes used in logistics) in a single GXO warehouse.
- **[Apptronik](https://apptronik.com/apollo/apollo-2){:target="_blank"}**: customers can choose Apollo 2 with legs or with a wheeled base.
- **[1X](https://www.1x.tech/order){:target="_blank"}** (with Norwegian roots): NEO is made for homes. You can order it for $20,000 or $499 per month, but the deliveries are only starting.

### Europe

- **[NEURA Robotics](https://neura-robotics.com/products/4ne1/){:target="_blank"}** (Germany): 4NE1 has 360° perception, and there is a version on wheels.
- **Hexagon** (Sweden): AEON stands on [two legs that end in wheels](https://www.humanoidsdaily.com/companies){:target="_blank"}, and in 2026 it started its [first production tasks](https://robotics.hexagon.com/new-milestone-with-bmw-group-industrial-humanoid-deployment/){:target="_blank"} at the BMW plant in Leipzig.
- **Oversonic Robotics** (Italy): RoBee, see above.
- **[Generative Bionics](https://finance.yahoo.com/technology/ai/articles/generative-bionics-introduces-gene-01-120000703.html){:target="_blank"}** (Italy): founded in Genoa by former IIT researchers and led by Daniele Pucci, the same researcher behind iRonCub. Its Gene.01 is covered by a smart skin that feels a person before contact.

{% include gallery id="gallery_makers" layout="half" caption="AgiBot A3 ([Runawaymo / WikiPortraits](https://commons.wikimedia.org/wiki/File:AGIBot_A3_at_2026_Web_Summit.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)), Unitree G1 ([Sayanesy](https://commons.wikimedia.org/wiki/File:Unitree_G1.jpg), CC0, cropped), Tesla Optimus ([Sikander Iqbal](https://commons.wikimedia.org/wiki/File:Optimus_bot_at_Tesla_showroom_-_20251118_-_01.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), cropped) and XPeng IRON ([Tim Wu](https://commons.wikimedia.org/wiki/File:XPeng_Iron_at_Auto_Guangzhou_2025_20251123.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/))" %}

The trick I like most in this list is the battery swap of the Walker S2:

{% include video id="mHP1WGlw5Wk" provider="youtube" title="Walker S2 - The World's First Humanoid Robot Capable of Autonomous Battery Swapping" %}

Other charging ideas are less clean. In [this video](https://x.com/Kai866/status/2100434511683260625){:target="_blank"} from September 2026, a humanoid lies in its transport case, pulls the charging cable out of its own pelvis and stands up. Practical, I admit, but, as the author of the post asks, couldn't it be a bit more elegant?

The list could be much longer: the [Humanoids Daily registry](https://www.humanoidsdaily.com/companies){:target="_blank"}, [Humanoid.guide](https://humanoid.guide/){:target="_blank"} and the [RoboZaps directory](https://blog.robozaps.com/b/humanoid-robot-companies){:target="_blank"} are good places to find the others.

### What they have in common

Look at these companies again: wheels (all four companies in the Korean group chose them), batteries replaced in minutes, cameras in the hands, 360° vision. To me it is a sign: even the companies that make humanoids know that the human body is not always the best design.

## NVIDIA® Jetson: the brain behind the rise of robots

Extra arms, extra eyes and wheels are only half of the story. A robot that goes beyond the human body also needs a brain that can control it. Five stereo pairs are useless if nothing on board can process them in real time. In my opinion, NVIDIA® understood this before its competitors. In 2014 it launched the [Jetson TK1](https://nvidianews.nvidia.com/news/nvidia-unveils-first-mobile-supercomputer-for-embedded-systems){:target="_blank"}, "the world's first mobile supercomputer for embedded systems": 326 GFLOPS and a full CUDA toolkit on a [$192](https://www.cnx-software.com/2014/03/26/192-nvidia-jetson-tk1-development-board-with-tegra-k1-quad-core-cortex-a15-soc/){:target="_blank"} board. I put one on [MyzharBot v3](/projects/myzharbot/myzharbot-v3/), and that choice changed my life: it took me into the Jetson Champions program and then to [NVIDIA® GTC 2015](/events/2015/gtc-2015/).

The key was not only the hardware: from the first board, Jetson ran Ubuntu with the same CUDA tools used on desktop GPUs, so every robotics developer could move code from a PC to a robot. Many generations followed. These are the ones that, to me, mark the way from makers to humanoids:

- **Jetson Nano (2019)**: [$99](https://nvidianews.nvidia.com/news/nvidia-announces-jetson-nano-99-tiny-yet-mighty-nvidia-cuda-x-ai-computer-that-runs-all-ai-models){:target="_blank"}, AI for makers and students;
- **Jetson AGX Thor (2025)**: [generally available in August 2025](https://nvidianews.nvidia.com/news/nvidia-blackwell-powered-jetson-thor-now-available-accelerating-the-age-of-general-robotics){:target="_blank"}, a Blackwell GPU for humanoids and general robotics, with the developer kit starting at $3,499. Boston Dynamics, Figure and Agility Robotics are among the early adopters;
- **Jetson T3000 and T2000 (announced in 2026)**: [smaller Thor modules](https://blogs.nvidia.com/blog/jetson-thor-robotics-edge-ai-agent/){:target="_blank"} for mass-market robots, expected in the first quarter of 2027. The T3000 delivers 865 TFLOPS in FP4, a low-precision format for AI that can't be compared with the GFLOPS of the TK1, at about half the size and power of the T5000, the current top module;
- **Jetson Orin Nano 2 (announced in 2026)**: according to NVIDIA®, twice the inference performance of the Orin Nano Super, expected in the first half of 2027. I wrote about it [here](/posts/jetson_orin_nano_2_announced/).

Twelve years after the TK1, NVIDIA® says that [more than 3 million developers](https://nvidianews.nvidia.com/news/nvidia-announces-jetson-orin-nano-2-robotics-computer-to-redefine-entry-level-edge-ai){:target="_blank"} are building on its robotics stack. If you want to start with CUDA on a Jetson, my [CUDA compute capability table](/tutorials/cuda/cuda-compute-capability/) includes the Jetson modules, from the TK1 to Thor.

## AI chips for robots beyond NVIDIA®: AMD, Qualcomm and more

NVIDIA® is no longer alone, and that's good news for all of us robotics developers. If our software is based on [ROS 2](/tutorials/ros2/), most of the application code can move from one platform to another, even if the GPU and NPU code still depends on the vendor.

### AMD

AMD has sold the FPGA-based Kria robotics kit since 2022, but in July 2026, at its Advancing AI event, it took a much bigger step into "physical AI" with three announcements:

- the [Ryzen AI Embedded X100](https://newsroom.amd.com/news/aai-2026-ryzen-ai-embedded-x100/){:target="_blank"} processors, with up to 16 Zen 5 CPU cores, a GPU and an NPU (the part dedicated to AI) on the same chip, designed to run 24/7 for up to 10 years, with production expected by the end of 2026;
- the [Kria AI](https://newsroom.amd.com/news/aai-2026-kria-robotics-dev-platform/){:target="_blank"} system-on-module and the **Robotics Developer Platform** built around it, [open for orders since December](https://www.amd.com/en/blogs/2026/order-the-amd-kria-ai-robotics-developer-platform-now.html){:target="_blank"};
- the [Open Robotics Partner Network](https://newsroom.amd.com/news/aai-2026-robotics-partner-network/){:target="_blank"}.

The software side is AMD's open ROCm stack, and in December AMD also [acquired Robotec.ai](https://www.eenewseurope.com/en/amd-acquires-robotec-ai-to-boost-physical-ai-development/){:target="_blank"}, a Polish company specializing in robotics simulation: with a good simulator, you can test a robot in a virtual world before building the real one.

For [ROSCon 2026](/events/2026/roscon2026/) in Toronto, AMD [announced a demo](https://newsroom.amd.com/news/media-alert-amd-roscon-2026/){:target="_blank"} of Foundation Robotics' Phantom MKI humanoid, with its full-body control stack running on a Ryzen AI Embedded processor.

### Qualcomm

At [CES 2026](https://www.qualcomm.com/news/releases/2026/01/qualcomm-introduces-a-full-suite-of-robotics-technologies-power){:target="_blank"}, Qualcomm introduced a full robotics architecture and the **Dragonwing IQ10**, a processor for industrial mobile robots and full-size humanoids. The detail I like most is that it can handle [up to 20 cameras](https://docs.qualcomm.com/doc/87-A2811-1/87-A2811-1_REV_A_Qualcomm_Dragonwing_IQ10_Series_Platform_Product_Brief.pdf){:target="_blank"} at the same time: far more than two eyes. Robot makers are interested too: Figure is working with Qualcomm on its next compute architecture, and NEURA Robotics signed a [strategic collaboration](https://www.qualcomm.com/news/releases/2026/03/neura-robotics-and-qualcomm--enter-strategic-collaboration-to-ad){:target="_blank"} in March. In June, at Computex, Qualcomm also presented the [Dragonwing IQ10 Robotics Reference Design](https://www.qualcomm.com/news/onq/2026/06/dragonwing-iq10-robotics-reference-design){:target="_blank"}.

Qualcomm is also buying the software and the communities around robots:

- **Arduino**: in October 2025 Qualcomm [announced the acquisition](https://www.qualcomm.com/news/releases/2025/10/qualcomm-to-acquire-arduino-accelerating-developers--access-to-i){:target="_blank"}, [now completed](https://www.arduino.cc/qualcomm-faq/){:target="_blank"}, of the open-source hardware company born in Ivrea, Italy, that has taught electronics to millions of makers. Together with the news came the [Arduino UNO Q](https://www.arduino.cc/product-uno-q){:target="_blank"}, a "dual-brain" board that pairs a Dragonwing processor running Linux with a real-time microcontroller: exactly the architecture of a small robot.
- **PickNik Robotics**: in September 2026 Qualcomm [announced the acquisition](https://evertiq.com/news/2026-09-24-qualcomm-to-acquire-picknik-to-advance-open-robotics-ecosystem){:target="_blank"} of the company behind [MoveIt](https://moveit.ai/){:target="_blank"}, the best-known open-source framework for moving a robot arm with ROS 2.

### The other chip makers to watch

A note before the numbers: TOPS means trillions of operations per second, and it tells you how fast a chip can run AI models. But it depends on the precision: the same chip can deliver in INT4 twice the TOPS that it delivers in INT8. Memory and software count too, so don't read these numbers as a ranking.

- **Intel**: the [Core Ultra Series 3](https://www.intel.com/content/www/us/en/newsroom/news/artificial-intelligence/intel-core-ultra-series-3-for-edge-ai-robotics.html){:target="_blank"} processors put CPU, GPU and NPU on one chip, and, [according to Intel](https://www.edge-ai-vision.com/2026/05/intel-core-ultra-series-3-the-new-standard-for-edge-ai-robotics-compute/){:target="_blank"}, they are now the on-board brain of the Italian RoBee.
- **D-Robotics**: a Chinese company focused on chips for robots. Its [RDK S100 and S600](https://developer.d-robotics.cc/rdk_s_doc/en/RDK){:target="_blank"} development kits go from 80 to 560 TOPS.
- **Texas Instruments**: the Jacinto family was born for cars, but it is a good fit for robots too. The [SK-TDA4VM](https://www.ti.com/tool/SK-TDA4VM){:target="_blank"} starter kit delivers 8 TOPS and connects up to eight cameras with an add-on card, and TI has an open [Robotics SDK](https://github.com/TexasInstruments/edgeai-robotics-sdk){:target="_blank"} based on ROS. The same chip is on the open-hardware [BeagleBone AI-64](https://www.beagleboard.org/boards/beaglebone-ai-64){:target="_blank"}.
- **Hailo**: it makes accelerators for small robots and makers. The [Hailo-10H](https://hailo.ai/products/ai-accelerators/hailo-10h-ai-accelerator/){:target="_blank"} delivers 40 TOPS in INT4 (20 in INT8) with a typical power consumption of 2.5 W, and it is also available on the [Raspberry Pi AI HAT+ 2](https://www.raspberrypi.com/products/ai-hat-plus-2/){:target="_blank"}.
- **DEEPX**: a Korean company. Its [DX-M1](https://deepx.ai/products/dx-m1/){:target="_blank"} delivers 25 TOPS (INT8) on an M.2 module rated at about 5 W, and it is in the [robot platform](https://www.manilatimes.net/2025/12/03/tmt-newswire/pr-newswire/hyundai-motor-kias-robotics-lab-and-deepx-begin-commercialization-for-next-generation-on-device-ai-robot-platform/2236108){:target="_blank"} developed together with the Robotics LAB of Hyundai and Kia.
- **XPeng and Tesla**: robot makers that design their own chips. XPeng puts [three Turing chips](https://www.xpeng.com/pressroom/news/01a03797fccda01e0de68a02a256006a){:target="_blank"} in each IRON, and Tesla plans to use its upcoming AI5 chip in Optimus.

## My wish for 2027

More competition between chip makers means better and cheaper robot brains for everybody. I hope the industry uses them to build robots that do what we can't, not just robots that look like us. And if a robot needs a tool, I hope somebody designs a better hand and a better tool together.

Which robot that overcomes human limits would you add to this list? Tell me on your favorite social network: you can find all my profiles on [Linktree](https://linktr.ee/myzhar){:target="_blank"}.
