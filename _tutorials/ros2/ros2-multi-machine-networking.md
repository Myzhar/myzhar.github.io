---
title: "ROS 2 on Multiple Machines: ROS_DOMAIN_ID and Discovery"
date: 2026-12-08 14:20:00 +01:00
last_modified_at: 2026-12-19 00:38:59 +01:00
short_title: "ROS 2 on Multiple Machines"
description: "Nodes on two machines can't see each other? Run ROS 2 on multiple machines: ROS_DOMAIN_ID, discovery, static peers, Zenoh, firewall, Docker, WSL2 and Jetson."
excerpt: "Why ROS 2 nodes on different machines can't see each other, and how to fix it: domain ID, discovery, networks without multicast, firewall, Docker, WSL2, Jetson."
author: "Walter Lucetti"
index: 1150
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/ros2/ros2-multi-machine-networking.jpg
  overlay_flip: true
  teaser: /assets/images/ros2/ros2-multi-machine-networking.jpg
  og_image_alt: "ROS 2 logo above the title ROS 2 on Multiple Machines: ROS_DOMAIN_ID and Discovery in glowing sky blue, with a laptop linked to a robot"
  actions:
    - label: "<i class='fas fa-globe'></i> Official ROS 2 Website"
      url: "https://www.ros.org/"
      target: _blank
    - label: "<i class='fas fa-book'></i> ROS_DOMAIN_ID Docs"
      url: "https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Domain-ID.html"
      target: _blank
layout: single
classes: single
categories:
  - "Tutorials"
tags:
  - "ROS 2"
  - "Middleware"
  - "Networking"
---

## Introduction

Sooner or later every ROS 2 project leaves the single computer. The drivers run on the robot, perception runs on an NVIDIA Jetson, and you want RViz on your laptop to see it all. It worked perfectly on a single computer, so you split the nodes across two machines and type `ros2 topic list` on the laptop:

```bash
$ ros2 topic list
/parameter_events
/rosout
```

Nothing. No error, no warning, just the two topics that every node creates. I receive this question in support tickets almost every week, and it comes in many flavors: "it works with the cable but not on Wi-Fi", "I see the topics but `ros2 topic echo` prints nothing", "it works on the host but not in Docker", "my laptop runs WSL2 and cannot see the robot".

In [Install ROS 2 on Ubuntu: Jazzy, Lyrical and Humble](/tutorials/ros2/installing-ros2/) I promised to explain the `ROS_DOMAIN_ID` environment variable that we put in `~/.ros2_config.bash`. This is that tutorial. `ROS_DOMAIN_ID` is only the starting point, though: to make multiple machines work together reliably, you need to understand how ROS 2 nodes find each other, and what can get in the way.

By the end of this tutorial you will be able to:

- Explain how **discovery** works in ROS 2, and why there is no "master" to configure.
- Use `ROS_DOMAIN_ID` to isolate groups of machines, and choose a safe value.
- Limit or extend discovery with `ROS_AUTOMATIC_DISCOVERY_RANGE` and `ROS_STATIC_PEERS`.
- Make ROS 2 work on networks without multicast, using static peers, the **Fast DDS Discovery Server** or **Zenoh**.
- Avoid the classic traps of **Docker** (shared memory), **WSL2** (NAT networking), **Jetson** (mixed distributions, Wi-Fi power saving) and machines with several network interfaces.
- Diagnose a "my nodes can't see each other" problem with a short checklist.

## Prerequisites

1. **ROS 2 installed** on every machine; follow my [Installing ROS 2](/tutorials/ros2/installing-ros2/) tutorial if needed. Every ROS 2 command in this tutorial was tested on **Jazzy** and **Lyrical**; where the two distributions behave differently, I point it out. The platform-specific steps for WSL2, Wi-Fi and Jetson come from the official documentation and from my experience.
2. **The ROS 2 middleware basics**: what an RMW is and how to switch it with `RMW_IMPLEMENTATION`. Review [ROS 2 Middleware Explained: DDS, Zenoh and RMW](/tutorials/ros2/understanding-ros2-middleware/) if needed.
3. **Two machines on the same network**, or two Docker containers if you want to experiment on a single computer. That's how I ran most of the tests for this tutorial: every container on a Docker bridge network has its own IP address, so for ROS 2 it is a separate machine.
4. **Basic networking**: IP addresses, subnets, and the idea of a UDP port.

## How ROS 2 nodes find each other

If you come from ROS 1, you remember `roscore` and the `ROS_MASTER_URI` variable: every node registered with the master, and the master told each node who to connect to. On a single machine this is simple, but on a multi-machine system the master becomes the weak point:

- **Every node must reach the master**, and no node can work until the master is up. Every machine must also be reachable by name or IP from all the others, which is why so many ROS 1 setups depended on `ROS_IP` or `ROS_HOSTNAME`, or on careful `/etc/hosts` files.
- **The master is a single point of failure.** If the machine running `roscore` crashes or leaves the network, existing connections keep working, but no node can find a new publisher, subscriber or service. The parameter server, which lives in the master, is gone too. A restarted master knows nothing about the nodes that are already running, so in practice you restart the whole system.
- **A machine that loses the master is cut off from anything new**, even if it can still reach the other machines: its existing connections keep working, but its nodes cannot register new topics or discover the nodes started after the disconnection.
- **One master means one system.** Several robots that must share some topics but stay independent require extra packages, such as `multimaster_fkie`, to synchronize multiple masters.

ROS 2 has **no master**. With the DDS middlewares, which are the default, each node finds the others by itself through a process called **discovery**:

1. Every ROS 2 process creates a DDS **participant** (in recent distributions, one per context, which in practice means one per process, shared by all the nodes in it).
2. When it starts, the participant announces itself by sending small UDP packets to a well-known **multicast** address, `239.255.0.1`, on a port computed from the domain ID (`7400` for domain `0`). It keeps repeating the announcement periodically.
3. Every participant listening on the same multicast group receives the announcement and replies directly, using **unicast** UDP. The two participants then exchange the list of their publishers, subscriptions, services and actions.
4. When a publisher and a subscription with the same topic name, the same message type and compatible [QoS](/tutorials/ros2/understanding-ros2-qos/) are found, the data starts flowing directly between the two processes, peer-to-peer.

This design is great when it works: no central point of failure, nothing to configure, and machines can join and leave at any moment. But it relies on two assumptions that are not always true: **multicast must reach every machine**, and **every machine must be able to reach the others on the UDP ports** that DDS chooses. Most of this tutorial is about what to do when one of them fails.

The diagram below compares the default multicast discovery with the two alternatives we will see later: the Fast DDS Discovery Server and Zenoh. Click on it to enlarge it:

{% include figure popup=true image_path="/assets/images/tutorials/ros2_multi_machine/discovery-modes.svg" alt="Diagram comparing three ROS 2 discovery architectures for a laptop, a robot and a Jetson. 1, DDS multicast: every machine talks to every other machine through UDP multicast 239.255.0.1:7400; there is nothing to configure, but multicast must work on the network. 2, Fast DDS Discovery Server: every machine connects to a server on UDP port 11811 for discovery, while data stays peer-to-peer. 3, Zenoh: every machine runs an rmw_zenohd router on TCP port 7447, and the routers are connected with explicit endpoints." caption="The three ways ROS 2 machines can discover each other: DDS multicast (the default), the Fast DDS Discovery Server, and Zenoh routers." %}

> :pushpin: **Note**: discovery is performed by the **middleware**, not by ROS 2 itself. All the machines in your system must use the **same RMW implementation**. In my tests Fast DDS and Cyclone DDS nodes could exchange topics, but cross-vendor communication has known limitations with services and actions (see the [middleware tutorial](/tutorials/ros2/understanding-ros2-middleware/)), and Zenoh cannot talk to DDS directly. Pick one RMW and set `RMW_IMPLEMENTATION` to the same value everywhere.

## Your first multi-machine test

Before touching any configuration, let's check that the default setup works. You need two machines connected to the same network, for example a desktop and a laptop on the same Ethernet switch, with the same ROS 2 distribution and the same RMW.

On the first machine:

```bash
ros2 run demo_nodes_cpp talker
```

On the second machine:

```bash
ros2 run demo_nodes_cpp listener
```

If the listener prints `I heard: [Hello World: 1]` and so on, congratulations: multicast works on your network, and you can skip to the [`ROS_DOMAIN_ID` section](#ros_domain_id-isolating-groups-of-machines). If the listener stays silent, the first thing to check is whether multicast packets travel between the two machines. ROS 2 has a dedicated tool for this test. On the first machine:

```bash
$ ros2 multicast receive
Waiting for UDP multicast datagram...
```

On the second machine:

```bash
$ ros2 multicast send
Sending one UDP multicast datagram...
```

If multicast works, the first machine prints the IP address of the sender and exits:

```bash
Received from 172.18.0.3:42468: 'Hello World!'
```

Repeat the test in the opposite direction: multicast can work in one direction and not in the other, for example when only one of the two machines has a firewall. If the packet never arrives, the problem is in the network, in the firewall, or in the choice of network interface on a machine with more than one, not in ROS 2. Jump to [the firewall](#the-firewall) or to [networks without multicast](#when-multicast-does-not-work-wi-fi-vpns-and-the-cloud).

> :bulb: **TIP**: `ros2 multicast` uses the multicast group `225.0.0.1` and port `49150` by default, not the ones used by DDS. Some network switches always forward the default group but filter others, so a successful default test doesn't guarantee that DDS multicast gets through. To test the group that DDS actually uses, add `--group 239.255.0.1` to both commands. Neither test proves that the DDS ports are open in the firewall.

## `ROS_DOMAIN_ID`: isolating groups of machines

Once discovery works, it works for everybody. Every ROS 2 node on the network sees every other node, and that becomes a problem as soon as there are two robots, or two developers, on the same network. Your RViz starts showing the point cloud of your colleague's robot, your `cmd_vel` moves the wrong robot, and `ros2 node list` is full of nodes you never started.

The **domain ID** is the DDS mechanism to split one physical network into multiple **logical networks**. With the default discovery, nodes in the same domain discover each other and communicate; nodes in different domains ignore each other completely. All ROS 2 nodes use domain `0` by default, and you select a different one with the `ROS_DOMAIN_ID` environment variable:

```bash
export ROS_DOMAIN_ID=42
```

You can verify it in a few seconds. With the talker in domain `5`, a listener in domain `6` receives nothing, while a listener in domain `5` works as usual:

```bash
# Terminal 1
ROS_DOMAIN_ID=5 ros2 run demo_nodes_cpp talker

# Terminal 2: different domain, prints nothing
ROS_DOMAIN_ID=6 ros2 run demo_nodes_cpp listener

# Terminal 3: same domain, receives the messages
ROS_DOMAIN_ID=5 ros2 run demo_nodes_cpp listener
```

Isolation is the reason why the `~/.ros2_config.bash` script of the [installation tutorial](/tutorials/ros2/installing-ros2/#a-useful-ros-2-terminal-configuration) contains the `domain_id` variable and prints the active domain every time you open a terminal.

> :bulb: **TIP**: when two machines don't talk to each other, **the very first thing I check is that both use the same domain ID**.

### How the domain ID works

The domain ID is not a "tag" added to the messages: DDS uses it to compute the **UDP ports** of discovery and communication. The ports for domain `d` and participant number `p` (each process on a machine takes the lowest free number: `p = 0` for the first one, `p = 1` for the second, and so on) are:

| Port                | Formula                  | Domain 0, first process |
| ------------------- | ------------------------ | ----------------------- |
| Discovery multicast | `7400 + 250 * d`         | `7400`                  |
| User data multicast | `7401 + 250 * d`         | `7401`                  |
| Discovery unicast   | `7410 + 250 * d + 2 * p` | `7410`                  |
| User data unicast   | `7411 + 250 * d + 2 * p` | `7411`                  |

Nodes in different domains simply listen on different ports, so they never hear each other.

The constants in these formulas come from the RTPS standard, which DDS uses for discovery: **7400** is the *port base*, **250** is the *domain ID gain*, and **2** is the *participant ID gain*. The middleware lets you change them in its configuration, but I have never needed to. If you do change them, use the same values on every machine, or the machines will never meet.

This port scheme has three practical consequences:

- **The valid range is limited.** UDP ports stop at 65535, so the highest possible domain ID is **232**. Try 233 and the node doesn't even start (`portBase` in the message is the port base we just saw):

  ```bash
  $ ROS_DOMAIN_ID=233 ros2 run demo_nodes_cpp talker
  [RTPS Error] Calculated port number is too high. Probably the domainId is over 232 or portBase is too high.
  ```

- **Not every valid value is safe.** On Linux, the ports from 32768 to 60999 are, by default, the **ephemeral ports** that the operating system assigns to outgoing connections. Domain IDs whose ports fall in that range can collide with other programs. The [official recommendation](https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Domain-ID.html){:target="_blank"} is simple: **choose a domain ID between 0 and 101**.
- **The number of processes per machine is limited.** Each process uses two more unicast ports, so after about 120 ROS 2 processes on the same machine, the ports of one domain spill into the next one. With a domain ID close to 101, the limit is even lower, because the ports reach the ephemeral range sooner: the official documentation calculates a maximum of 54 processes for domain 101. Cyclone DDS, as configured by ROS 2, is stricter: it allows 32 processes per machine and domain, and the 33rd fails to start. You will rarely hit these limits, but now you know why the numbers are what they are.

> :pushpin: **Note**: the domain ID **isolates**; it does not **protect**. Anybody on the network who sets the same domain ID sees your topics and can publish on them. If you need authentication and encryption, look at [SROS 2](https://docs.ros.org/en/jazzy/Tutorials/Advanced/Security/Introducing-ros2-security.html){:target="_blank"}, the ROS 2 security tools based on DDS Security.

### How I assign domain IDs

My rule, after a few years of shared labs and trade fair booths, is **one domain ID per robot**, written on a label on the robot itself. Every machine that works with that robot, including the laptops of the people who connect to it, uses the same ID. Developers who work only in simulation get a personal domain ID, so their simulated robots never meet the real ones.

Avoid domain `0` on any network that you share with other people: it is the default, so it is the domain where every new ROS 2 user lands without knowing it.

> :bulb: **TIP**: the domain ID is a DDS concept, and everything we have seen so far, from the port formulas to the safe range, is about how DDS works. Yet `ROS_DOMAIN_ID` **works with Zenoh too**, through a completely different mechanism that we will see in the [Zenoh section](#solution-3-zenoh). One domain per robot stays a good rule whatever the middleware, and I keep the IDs between 0 and 101, so the same configuration works with both.

## Controlling the discovery range

The domain ID decides *who* you talk to. Two more environment variables, available since Iron, decide *how far* discovery goes. You will use them more often than you expect. Note that only the DDS-based RMWs that ship with ROS 2 implement them.

### `ROS_AUTOMATIC_DISCOVERY_RANGE`

This variable takes one of four values:

| Value            | Behavior                                                                                   |
| ---------------- | ------------------------------------------------------------------------------------------ |
| `SUBNET`         | The default. Discover every node reachable via multicast, normally the whole local network |
| `LOCALHOST`      | Discover only the nodes running on the same machine                                        |
| `OFF`            | Don't discover any other node, not even on the same machine                                |
| `SYSTEM_DEFAULT` | Don't change anything: use the configuration of the middleware, for example an XML profile |

`LOCALHOST` is the value I set on my laptop when I work on a train, at a conference, or on any network I don't control: my nodes keep working, and nobody else's nodes appear in my graph. With `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` on both of my test machines, the talker and the listener ignore each other. Keep in mind that `LOCALHOST` limits the discovery that your nodes start; as the table below shows, a remote node that lists your IP address as a static peer can still reach them. It is a convenience, not a protection: for that, use the firewall or SROS 2.

### `ROS_STATIC_PEERS`

`ROS_STATIC_PEERS` is a semicolon-separated list of IP addresses that ROS 2 contacts **directly**, with unicast, in addition to the automatic discovery:

```bash
export ROS_STATIC_PEERS="192.168.1.20;192.168.1.21"
```

It has two uses. The first is to reach machines that multicast cannot reach, for example across a router or on a Wi-Fi network that filters multicast. The second is to build a "private" system: with `LOCALHOST` and a static peer, a machine talks to its own nodes and to the listed machines, and ignores everybody else on the network.

From my tests with Fast DDS on two machines:

| Machine A                   | Machine B                   | Result                                            |
| --------------------------- | --------------------------- | ------------------------------------------------- |
| `LOCALHOST`                 | `LOCALHOST`                 | No communication                                  |
| `LOCALHOST` + static peer B | `LOCALHOST` + static peer A | Communication                                     |
| `LOCALHOST` + static peer B | `LOCALHOST`                 | Communication, because A contacts B and B replies |
| `OFF` + static peer B       | `OFF` + static peer A       | No communication: `OFF` disables static peers too |

Even though declaring the peer on one side is enough, I always set it on both machines: the configuration is symmetric and easier to understand, and if one machine comes back with a new IP address, the peer you didn't update still finds it.

> :warning: **`ROS_LOCALHOST_ONLY` is gone**: older tutorials, including many answers on the internet, use `ROS_LOCALHOST_ONLY=1` to limit ROS 2 to the local machine. In **Jazzy** it is deprecated but still honored, with a clear warning:
>
> ```bash
> [WARN] [rcl]: ROS_LOCALHOST_ONLY is deprecated but still honored if it is enabled. Use ROS_AUTOMATIC_DISCOVERY_RANGE and ROS_STATIC_PEERS instead.
> ```
>
> In **Lyrical** it has been removed, and it is **silently ignored**: I started a talker with `ROS_LOCALHOST_ONLY=1` on one machine, and the listener on the other machine received every message. If you upgrade from Jazzy and rely on it, replace it with `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`.

## When multicast does not work: Wi-Fi, VPNs and the cloud

Multicast works out of the box on a wired network with a simple switch. It is a different story on:

- **Wi-Fi networks.** Many access points, especially corporate ones, filter multicast or convert it to slow broadcast transmissions. Guest networks often isolate the clients from each other, which blocks unicast too.
- **VPNs**, which usually don't carry multicast at all.
- **Cloud machines and different subnets**, because routers don't forward multicast between networks.
- **Docker bridge networks and WSL2 in NAT mode**, towards the rest of the LAN, which we will see later.

There is also a performance problem. With multicast discovery, every participant talks to every other participant, and the discovery traffic grows quickly with the number of processes. On a busy Wi-Fi network with dozens of nodes, discovery alone can take a noticeable part of the bandwidth, and that's the moment when ROS 2 on Wi-Fi gets its bad reputation.

You have three solutions, from the simplest to the most powerful.

### Solution 1: static peers

If you have a few machines with fixed IP addresses, `ROS_STATIC_PEERS` from the previous section is all you need. It requires no extra process, and it is the first thing I try when a laptop must talk to a robot over Wi-Fi. Configure fixed IP addresses (or DHCP reservations) on the robots; otherwise, the configuration breaks at the next reboot.

### Solution 2: the Fast DDS Discovery Server

With Fast DDS, the default RMW, you can replace multicast discovery with a **Discovery Server**: a small process, running on one of the machines, that every participant contacts to learn about the others. It is a Fast DDS feature: with Cyclone DDS, use static peers or the Cyclone XML configuration instead. Only discovery goes through the server; the data still travels directly between the processes, as you can see in the second panel of the diagram. The result is that you need no multicast, and each participant talks only to the server instead of to every other participant.

Start the server on one machine, for example the robot with IP address `192.168.1.10`. The command is different in the two distributions, because Jazzy uses Fast DDS 2.14 and Lyrical uses Fast DDS 3:

```bash
# Jazzy: the server ID is required
fastdds discovery -i 0

# Lyrical: no server ID needed
fastdds discovery
```

The server listens on UDP port `11811` by default. Then, on **every** machine, including the robot itself, set the address of the server before starting the nodes:

```bash
export ROS_DISCOVERY_SERVER=192.168.1.10:11811
ros2 run demo_nodes_cpp talker
```

There is a trap in Jazzy. The nodes communicate, but the CLI shows nothing:

```bash
$ ros2 topic list
/parameter_events
/rosout
```

In Jazzy, to limit traffic, a normal client receives information only about the topics its own nodes use, and `ros2 topic list` has no nodes of its own. You must tell the CLI to act as a **super client**, which receives everything:

```bash
export ROS_SUPER_CLIENT=TRUE
ros2 daemon stop
ros2 topic list
```

In my tests on Lyrical, `ros2 topic list` showed all the topics even without `ROS_SUPER_CLIENT`. The reason is a change in Fast DDS 3: according to its documentation, the per-topic filtering is now part of the commercial Fast DDS Pro, and with the open-source version every client receives all the discovery information, like a super client. The CLI works out of the box, but discovery traffic is no longer filtered per client. Setting `ROS_SUPER_CLIENT` does no harm, so I keep it in the configuration of the machines where I use the CLI.

> :warning: **The domain ID doesn't isolate clients of the same server**: with `ROS_DISCOVERY_SERVER`, the DDS domain concept does not apply. In my tests on both Jazzy and Lyrical, a talker in domain 0 and a listener in domain 7, connected to the same server, exchanged messages. To isolate two robots, give each one its own Discovery Server, or run the two servers on different ports.

> :pushpin: **Note**: remember the [ROS 2 daemon](/tutorials/ros2/understanding-ros2-middleware/#ros-2-daemon-whats-that) from the middleware tutorial. It caches the graph, and it keeps the discovery configuration it had when it started. After changing `ROS_DISCOVERY_SERVER`, `ROS_SUPER_CLIENT`, `ROS_DOMAIN_ID` or any other discovery variable, run `ros2 daemon stop`; otherwise, the CLI keeps showing the old graph. This single command has solved a surprising number of "it doesn't work" reports.

#### Lyrical only: Easy Mode

Fast DDS 3 adds an even simpler option, not available in Jazzy. Set `ROS2_EASY_MODE` to the IP address of one machine, the same on every machine:

```bash
export ROS2_EASY_MODE=192.168.1.10
```

When the first node starts, Fast DDS launches a background daemon with a local Discovery Server, connected to the server of the machine you listed, and the nodes use it automatically:

```bash
The Fast DDS daemon has been started.
Server for Domain ID [0] started on port 7402
```

On two Lyrical machines, the talker, the listener and `ros2 topic list` worked with no other configuration. Unlike the plain Discovery Server, Easy Mode keeps the domain ID isolation. Two details to know: Easy Mode uses TCP, so the firewall must accept TCP traffic between the machines, and the background daemon keeps running after your nodes exit, with the configuration it had at startup. After changing `ROS2_EASY_MODE`, stop it with `fastdds discovery stop`, the same way you restart the ROS 2 daemon.

### Solution 3: Zenoh

[Zenoh](https://zenoh.io/){:target="_blank"}, which we met in the [middleware tutorial](/tutorials/ros2/understanding-ros2-middleware/#zenoh-and-rmw_zenoh-a-different-approach), was designed for exactly these networks. With `rmw_zenoh_cpp`, each node connects over **TCP** to a **Zenoh router** running on the same machine, and the routers connect to each other. No multicast, no range of UDP ports: one TCP port, `7447`, to open in the firewall on the router that accepts the connections, and it works across subnets, VPNs and the internet. Over the internet or any untrusted network, keep in mind that a default Zenoh router has no authentication or encryption: enable TLS and access control in the router configuration, or tunnel the connection through a VPN.

Install it and select it on every machine:

```bash
sudo apt install ros-$ROS_DISTRO-rmw-zenoh-cpp
export RMW_IMPLEMENTATION=rmw_zenoh_cpp
```

On the first machine, the robot with IP address `192.168.1.10`, start the router, then the nodes:

```bash
# Terminal 1
ros2 run rmw_zenoh_cpp rmw_zenohd

# Terminal 2
ros2 run demo_nodes_cpp talker
```

On the second machine, start the router, telling it to connect to the router of the robot, then the nodes:

```bash
# Terminal 1
ZENOH_CONFIG_OVERRIDE='connect/endpoints=["tcp/192.168.1.10:7447"]' ros2 run rmw_zenoh_cpp rmw_zenohd

# Terminal 2
ros2 run demo_nodes_cpp listener
```

The `connect/endpoints` setting is the important part. The default router configuration has multicast scouting **disabled**, so two routers never find each other by themselves: without the endpoint, my test listener received nothing. With it, the listener received every message on both Jazzy and Lyrical.

For more than two machines, choose one router as the hub, for example the robot, and connect the others to it, as in the third panel of the diagram. `ZENOH_CONFIG_OVERRIDE` is perfect for a quick setup; for a permanent one, copy the default router configuration file and point the `ZENOH_ROUTER_CONFIG_URI` variable to your version.

> :warning: **Set `ZENOH_CONFIG_OVERRIDE` only for the router**, as in the command above, and never `export` it in your `~/.bashrc` or in a terminal where you start nodes. The nodes read it too: a node started with it connects directly to the remote router instead of the local one, and in my test it received nothing, without any warning.

If you start a node without a router, `rmw_zenoh_cpp` tells you clearly what's wrong, which is a nice change after hunting for silent DDS problems:

```bash
[WARN] [rmw_zenoh_cpp]: Unable to connect to a Zenoh router. Have you started a router with `ros2 run rmw_zenoh_cpp rmw_zenohd`?
```

`ROS_AUTOMATIC_DISCOVERY_RANGE` and `ROS_STATIC_PEERS` are **not supported** by `rmw_zenoh_cpp`: with Zenoh, the routers and their endpoints are the discovery configuration. `ROS_DOMAIN_ID`, on the other hand, still works, even though Zenoh doesn't compute any UDP port from it. `rmw_zenoh_cpp` uses the domain ID as the first part of the **key** that identifies every topic, service and action on the Zenoh network. Two nodes in different domains publish and subscribe to different keys, so they are isolated exactly as with DDS, even when they are connected to the same Zenoh router. I verified it with two machines connected through Zenoh routers: with different domain IDs, the listener receives nothing.

In my experience, Zenoh is the best choice when the robot and the operator are on different networks, or when the link is Wi-Fi or cellular. On a wired network with a single vendor, a well-configured DDS works just as well, and has more tools and more years of production use behind it.

## The firewall

Ubuntu ships with the `ufw` firewall disabled, so on a fresh installation it is rarely the problem. On machines configured by an IT department, or where you enabled `ufw` yourself, it blocks discovery silently. You can check its status with:

```bash
sudo ufw status
```

The ports that ROS 2 needs depend on the discovery method:

| Discovery method             | Protocol and ports                                                                                                                                 |
| ---------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| DDS multicast (default)      | UDP, from `7400 + 250 * domain` upwards, plus incoming multicast traffic                                                                           |
| Fast DDS Discovery Server    | UDP `11811` on the server, plus the DDS unicast ports on every machine, because the server and the other participants contact each client directly |
| Fast DDS Easy Mode (Lyrical) | TCP between the machines                                                                                                                           |
| Zenoh                        | TCP `7447` on the router that accepts the connections                                                                                              |

Because the DDS ports depend on the domain ID and on the number of processes, the simplest rule that works on a robot network you trust is to accept all the traffic from your local subnet. Be aware that it opens every port, SSH included, to every machine of that subnet: it's fine on a dedicated robot network, not on a shared office or lab Wi-Fi.

```bash
sudo ufw allow from 192.168.1.0/24
```

Replace `192.168.1.0/24` with your subnet. If you need tighter rules, use the formulas of the [domain ID section](#how-the-domain-id-works) to compute the exact UDP ports for your domain.

## Machines with more than one network interface

A robot computer often has more network interfaces than you think: Ethernet for the lidar, Wi-Fi for the operator, `docker0` if Docker is installed, a VPN, and on Jetson developer kits the `l4tbr0` bridge created by the USB device mode. By default, Fast DDS announces **all** the addresses of the machine, and the other participants try them: in the best case, discovery is slower; in the worst case, the data is sent to an address that the other machine cannot reach. Cyclone DDS does the opposite: it uses a **single** interface, picked arbitrarily if several qualify, so it can silently choose the Wi-Fi instead of the cable, or `docker0`.

The fix is to tell the middleware which interface to use. With **Cyclone DDS**, create a `cyclonedds.xml` file:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<CycloneDDS xmlns="https://cdds.io/config">
  <Domain Id="any">
    <General>
      <Interfaces>
        <NetworkInterface name="eth0"/>
      </Interfaces>
    </General>
  </Domain>
</CycloneDDS>
```

and point the `CYCLONEDDS_URI` variable to it:

```bash
export CYCLONEDDS_URI=file://$HOME/cyclonedds.xml
```

With **Fast DDS**, create an XML profile with an **interface whitelist**, listing the IP address of the interface you want DDS to use:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<profiles xmlns="http://www.eprosima.com">
  <transport_descriptors>
    <transport_descriptor>
      <transport_id>udp_lan</transport_id>
      <type>UDPv4</type>
      <interfaceWhiteList>
        <address>192.168.1.20</address>
      </interfaceWhiteList>
    </transport_descriptor>
  </transport_descriptors>
  <participant profile_name="lan_only" is_default_profile="true">
    <rtps>
      <userTransports>
        <transport_id>udp_lan</transport_id>
      </userTransports>
      <useBuiltinTransports>false</useBuiltinTransports>
    </rtps>
  </participant>
</profiles>
```

Setting `useBuiltinTransports` to `false` also disables the shared memory transport between processes on the same machine, which is fine for a test, but costs performance on a robot. If you want to keep it, add a shared memory transport descriptor to `userTransports`, as described in the [Fast DDS shared memory transport documentation](https://fast-dds.docs.eprosima.com/en/latest/fastdds/transport/shared_memory/shared_memory.html){:target="_blank"}.

Load the profile with the profile variable, whose name changed with Fast DDS 3:

```bash
# Jazzy
export FASTRTPS_DEFAULT_PROFILES_FILE=$HOME/fastdds.xml

# Lyrical (the old name still works, with a deprecation warning)
export FASTDDS_DEFAULT_PROFILES_FILE=$HOME/fastdds.xml
```

I tested both files on Jazzy and Lyrical with a machine connected to two networks. With the interface of the shared network selected, the other machine received the messages; with the other interface, it received nothing. The setting is honored.

## Docker

Docker is the most common way to run ROS 2 on a machine with a different Ubuntu version, and it is also the most common source of "I see the topic but receive no data" reports. There are two network modes to know.

### Bridge network: each container is a separate machine

With the default bridge network, each container has its own IP address on a virtual network inside the host. Containers on the same bridge network discover each other with multicast, and I used exactly this setup to test this tutorial. A container on a bridge network, however, is behind NAT: it can talk to the host, but it cannot be discovered by the other machines on your LAN. For anything beyond a test, use the host network.

### Host network: the shared memory trap

With `--net=host`, the container uses the network of the host directly, and for DDS it is the same machine. This is what you want for a robot, and it is also where the trap is hidden.

When two participants are on the same machine, Fast DDS does not send the data over the network: it uses **shared memory**, through files in `/dev/shm`, because it is much faster. But by default each container has its own private `/dev/shm`. The two participants see that they are on the same host, discover each other, and then try to exchange the data through shared memory segments that the other side cannot open. The result is the most confusing symptom in ROS 2:

```bash
$ ros2 topic list
/chatter
/parameter_events
/rosout
$ ros2 run demo_nodes_cpp listener
# ...silence
```

The topic is there, but no message ever arrives. I reproduced it with a Jazzy talker running on the host and a Jazzy listener in a container, and then tried all the combinations:

| Container options                                              | Topic visible | Data received |
| -------------------------------------------------------------- | :-----------: | :-----------: |
| `--net=host`                                                   | Yes           | **No**        |
| `--net=host --ipc=host`, container running as `root`           | Yes           | **No**        |
| `--net=host --ipc=host --user $(id -u):$(id -g)`               | Yes           | Yes           |
| `--net=host -v /dev/shm:/dev/shm`, container running as `root` | Yes           | **No**        |
| `--net=host -v /dev/shm:/dev/shm --user $(id -u):$(id -g)`     | Yes           | Yes           |
| `--net=host` with `FASTDDS_BUILTIN_TRANSPORTS=UDPv4`           | Yes           | Yes           |
| Bridge network (default)                                       | Yes           | Yes           |

The plain `--net=host` case failed in almost all my runs; once, right after the shared memory tests, data did get through. Don't take a lucky run as proof that your setup is right.

The second line surprised me the first time. `--ipc=host` shares `/dev/shm` with the host, but the shared memory files created by Fast DDS are writable only by their owner: when the container runs as `root` and the host nodes run as your user, the host nodes cannot write into the files created by the container. Mounting the host folder with `-v /dev/shm:/dev/shm` fails in the same way, for the same reason.

So you have two solutions:

1. **Share memory properly**: `--net=host`, plus `--ipc=host` or `-v /dev/shm:/dev/shm`, and the **same user ID** on both sides. You keep the performance of shared memory, which matters for big messages like images and point clouds.
2. **Disable shared memory** in the container, and use UDP over the loopback interface instead:

   ```bash
   docker run -it --net=host -e FASTDDS_BUILTIN_TRANSPORTS=UDPv4 <image>
   ```

   Setting the variable on one side is enough: a participant without shared memory announces only network addresses, so the other side has to reach it over UDP. It is simpler, and slower for big messages. Set it in the container, not on the host: exported on the host, it would disable shared memory for every local process.

With Docker Compose, the first solution looks like this:

```yaml
services:
  ros2:
    image: ros:jazzy-ros-base
    network_mode: host
    ipc: host
    # or, to share only the shared memory folder:
    # volumes:
    #   - /dev/shm:/dev/shm
    user: "1000:1000"   # the output of `id -u` and `id -g` on the host
    environment:
      - ROS_DOMAIN_ID=42
      - RMW_IMPLEMENTATION=rmw_fastrtps_cpp
```

Which one to choose? `--ipc=host` shares the whole IPC namespace of the host with the container, including System V shared memory and message queues; the volume shares only the `/dev/shm` folder that Fast DDS needs, which keeps the container a bit more isolated. Both also remove the 64 MB limit that Docker applies to the private `/dev/shm` of a container.

The same rules apply between two containers on the same host: I repeated the test with two Lyrical containers, both with `--net=host`, and they exchanged data only when sharing `/dev/shm` or with UDP-only transports. And remember that this trap is specific to Fast DDS, the default RMW: Cyclone DDS and Zenoh don't use shared memory with their default ROS 2 configuration.

> :bulb: **TIP**: if a process crashes, Fast DDS can leave orphan files in `/dev/shm`. They are normally cleaned up at the next start, but if you suspect a problem, `fastdds shm clean` removes the unused ones.

## WSL2

WSL2 is a great way to run ROS 2 on a Windows laptop, until you try to connect it to a robot. By default WSL2 uses **NAT networking**: Linux runs in a virtual machine with its own private network, so multicast doesn't leave the virtual machine, and the robot cannot reach the laptop.

On Windows 11 22H2 and later, the fix is **mirrored networking mode**, which mirrors the network interfaces of Windows into Linux and, among other things, adds [multicast support](https://learn.microsoft.com/en-us/windows/wsl/networking#mirrored-mode-networking){:target="_blank"}. Create or edit the file `%UserProfile%\.wslconfig` on Windows:

```ini
[wsl2]
networkingMode=mirrored
```

Then restart WSL from PowerShell with `wsl --shutdown`. Mirrored mode is half of the job: the **Hyper-V firewall** still blocks the incoming connections. Allow them with this command, in a PowerShell window with administrator privileges:

```powershell
Set-NetFirewallHyperVVMSetting -Name '{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}' -DefaultInboundAction Allow
```

This command opens **all** inbound traffic to WSL2, on every network your laptop joins, including the Wi-Fi of a café or a conference. On untrusted networks, restore it with `-DefaultInboundAction Block`, or create narrower rules with `New-NetFirewallHyperVRule`, limited to the ROS 2 ports and to your robot subnet.

The regular Windows Defender firewall can also block the traffic, so if it still doesn't work, check its rules for UDP traffic from your robot network.

If you are stuck with an older Windows version, NAT mode makes life hard for DDS, because the robot cannot start a connection towards WSL2. I haven't tested it, but Zenoh should be the most practical option: if the router in WSL2 is the one that connects, with `connect/endpoints` pointing to the router of the robot, it starts an outgoing TCP connection, which is exactly the kind of connection NAT allows.

## NVIDIA Jetson

Jetson boards are the most common "second machine" in a ROS 2 system, and they add a few traps of their own.

### The same distribution on every machine

**Communication between different ROS 2 distributions is not supported.** Message definitions, default settings and middleware versions change between distributions, and nobody tests that they still work together. This is a typical problem with Jetson, because the ROS 2 distribution is tied to the Ubuntu version of JetPack: JetPack 6 is based on Ubuntu 22.04, so the native distribution is Humble, while your laptop with Ubuntu 24.04 runs Jazzy.

Even the simplest test can surprise you. I started the `demo_nodes_cpp` talker on Jazzy and the listener on Lyrical: the two machines discovered each other, but the listener received nothing. `ros2 topic list -t` on Lyrical explains why:

```bash
$ ros2 topic list -t
/chatter [example_interfaces/msg/String, std_msgs/msg/String]
```

The demo nodes changed between the two distributions: the Jazzy talker publishes `std_msgs/msg/String`, while the Lyrical listener subscribes to `example_interfaces/msg/String`. Same topic, two different types, so DDS never connects them. In the same test, `ros2 topic echo /chatter` on Lyrical printed the Jazzy messages, because it subscribed with the publisher's type: the two `std_msgs/msg/String` definitions happen to be identical. That's the trap of mixed distributions: some things work, others don't, and only a test of your real nodes tells you which.

The solution is to run the **same distribution everywhere**, using Docker on the machines whose Ubuntu version doesn't match. On Jetson, the NVIDIA [Isaac ROS](https://nvidia-isaac-ros.github.io/){:target="_blank"} containers ship a specific ROS 2 distribution: check that it is the one your other machines run. JetPack 7, based on Ubuntu 24.04 and introduced with Jetson Thor, runs Jazzy natively, while a laptop with Lyrical needs Ubuntu 26.04, so you are back to a mixed system.

### Wi-Fi power saving

If your Jetson, or any other robot computer, is on Wi-Fi, check the power saving mode of the wireless card. When it is enabled, the card sleeps between transmissions, and the latency of the messages becomes irregular, with spikes of hundreds of milliseconds that look like a ROS 2 problem. Check it, and disable it, with:

```bash
iw dev wlan0 get power_save
sudo iw dev wlan0 set power_save off
```

Replace `wlan0` with the name of your wireless interface (`ip link` lists them). The setting is lost at reboot. To make it permanent with NetworkManager, create a file such as `/etc/NetworkManager/conf.d/wifi-powersave-off.conf` with this content:

```ini
[connection]
wifi.powersave = 2
```

Then restart NetworkManager with `sudo systemctl restart NetworkManager`. The restart drops the Wi-Fi connection for a moment, so don't do it over an SSH session on that same Wi-Fi unless you can reconnect.

### Big messages: images and point clouds

Everything in this tutorial uses tiny `String` messages. Real robots send camera images and point clouds, and the default network settings of Linux and of the middleware are not designed for messages of several megabytes. Each message is split into many UDP fragments. With best-effort QoS, if one fragment is lost, the whole message is lost; with reliable QoS, the missing fragments are sent again, which adds latency and can saturate the link. On a Jetson with a stereo camera, this is the most common reason why the point cloud is visible on the robot and disappears on the laptop.

The fix requires tuning the kernel network buffers and the middleware, and I covered it in my lightning talk at [ROSCon Global 2026](/posts/roscon2026-recordings/), "Where Did My Point Cloud Go?". All the commands are collected in the [DDS and Network Tuning for ROS 2](https://docs.stereolabs.com/docs/integrations/ros-2/dds-and-network-tuning){:target="_blank"} page of the ZED ROS 2 documentation. It was written for the [StereoLabs](https://www.stereolabs.com/){:target="_blank"} ZED cameras, but it applies to any ROS 2 node that publishes large messages. Remember that the tuning must be applied on **every** machine of the system, not only on the one that publishes.

## Synchronize the clocks

Last but not least, one problem has nothing to do with discovery, yet it appears only with multiple machines. Every ROS 2 message with a header carries a timestamp from the clock of the machine that created it. If the clocks of the robot and the laptop differ by a few hundred milliseconds, RViz complains that the transforms are "in the future" or too old, and drops the data, even though the network is perfect.

Install a time synchronization service on every machine, for example [chrony](https://chrony-project.org/){:target="_blank"}:

```bash
sudo apt install chrony
chronyc tracking
```

`chronyc tracking` shows the offset of the local clock from the reference. On a robot without internet access, configure one machine, for example the robot computer, as the time server for the others. I will come back to timestamps and transforms in the tutorials on TF2 and simulation time.

## Troubleshooting checklist

When two machines don't see each other, go through these checks in order. Most problems are solved in the first five.

1. **Same `ROS_DOMAIN_ID`** on every machine: `echo $ROS_DOMAIN_ID`. An empty value means `0`.
2. **Same `RMW_IMPLEMENTATION`** on every machine. An empty value means the default, Fast DDS.
3. **Same ROS 2 distribution** on every machine: `echo $ROS_DISTRO`.
4. **Discovery range**: `ROS_AUTOMATIC_DISCOVERY_RANGE` must not be `LOCALHOST` or `OFF`, unless you use static peers. On Jazzy, check that `ROS_LOCALHOST_ONLY` is not set.
5. **Restart the daemon** after changing any variable: `ros2 daemon stop`.
6. **The machines reach each other**: `ping` in both directions.
7. **Multicast works**: `ros2 multicast receive` on one machine, `ros2 multicast send` on the other, in both directions, also with `--group 239.255.0.1`. If it fails, use static peers, the Discovery Server or Zenoh.
8. **The firewall** accepts the traffic: `sudo ufw status`.
9. **Topics visible, but no data**: check that publisher and subscription use the same type with `ros2 topic list -t`. With Fast DDS on the same host or in Docker, suspect shared memory; between machines, check the [QoS compatibility](/tutorials/ros2/understanding-ros2-qos/), then the network interfaces and the tuning for big messages.
10. **Data received, but RViz drops it**: synchronize the clocks.

## Conclusion

ROS 2 has no master: nodes find each other through **discovery**, which by default uses UDP multicast and then talks peer-to-peer.

The **domain ID** splits one network into isolated logical networks. It does so by changing the UDP ports, so on Linux the recommended values are 0 to 101. `ROS_AUTOMATIC_DISCOVERY_RANGE` and `ROS_STATIC_PEERS` control how far discovery goes, and replace `ROS_LOCALHOST_ONLY`, which is silently ignored in Lyrical. When multicast is not available, **static peers**, the **Fast DDS Discovery Server** and **Zenoh** all solve the problem, with increasing power and setup effort.

Finally, most multi-machine problems are not in ROS 2 at all: a container that cannot share memory with the host, WSL2 hidden behind NAT, two distributions that don't agree on a message type, a Wi-Fi card that sleeps, or two clocks that disagree. Now you know where to look.

## Test your knowledge

**1. A talker runs with `ROS_DOMAIN_ID=5` and a listener on the same network runs with `ROS_DOMAIN_ID=6`. What happens?**

- a) The listener receives the messages, because the domain ID affects only the node names
- b) The listener receives nothing, because nodes in different domains use different UDP ports and never discover each other
- c) The listener receives the messages with a warning
- d) Both nodes fail to start

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) The listener receives nothing, because nodes in different domains use different UDP ports and never discover each other</strong><br>
DDS uses the domain ID to compute the discovery and data ports: <code>7400 + 250 * domain</code> for discovery multicast. Nodes in different domains listen on different ports and ignore each other completely, without any error or warning.
</details>

---

**2. Which domain IDs are in the officially recommended range on a Linux machine with the default configuration? (select all that apply)**

- a) `0`
- b) `42`
- c) `101`
- d) `150`
- e) `233`

<details>
<summary>Show correct answers</summary>
<br>
<strong>a) 0, b) 42, c) 101</strong><br>
The official recommendation is a domain ID between 0 and 101. Domain 0 is in the range, but remember that it is the default, so avoid it on shared networks. The ports of domain 150 fall in the Linux ephemeral port range (32768 to 60999) and can collide with other programs. Domain 233 is not valid at all: its ports would exceed 65535, and the node refuses to start.
</details>

---

**3. A container started with `--net=host` shows the `/chatter` topic published by a node on the host, but the listener in the container never receives a message. What is the most likely cause?**

- a) The QoS of the listener is incompatible
- b) The container uses a different domain ID
- c) Fast DDS tries to use shared memory, but the container has its own private `/dev/shm`
- d) Docker blocks multicast traffic in host network mode

<details>
<summary>Show correct answer</summary>
<br>
<strong>c) Fast DDS tries to use shared memory, but the container has its own private /dev/shm</strong><br>
The two participants see that they are on the same host and choose the shared memory transport, which cannot work across private <code>/dev/shm</code> folders. A different domain ID would hide the topic completely. Fix it with <code>--ipc=host</code> or <code>-v /dev/shm:/dev/shm</code> and the same user ID on both sides, or disable shared memory with <code>FASTDDS_BUILTIN_TRANSPORTS=UDPv4</code>.
</details>

---

**4. On Lyrical, you start a talker with `ROS_LOCALHOST_ONLY=1`. What happens to a listener running on another machine on the same network, in the same domain?**

- a) It receives nothing, because the talker is limited to localhost
- b) It receives the messages, because `ROS_LOCALHOST_ONLY` was removed and is silently ignored
- c) The talker refuses to start with an error
- d) It receives the messages only if `ROS_STATIC_PEERS` is set

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) It receives the messages, because ROS_LOCALHOST_ONLY was removed and is silently ignored</strong><br>
<code>ROS_LOCALHOST_ONLY</code> was deprecated in Jazzy, where it is still honored with a warning, and removed in Lyrical. Use <code>ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST</code> instead.
</details>

---

**5. Your robot and your laptop are on a Wi-Fi network that filters multicast. Which solutions allow them to communicate? (select all that apply)**

- a) Setting `ROS_STATIC_PEERS` with the IP address of the other machine
- b) Running a Fast DDS Discovery Server and setting `ROS_DISCOVERY_SERVER` on both machines
- c) Switching to `rmw_zenoh_cpp`, with a router on each machine and `connect/endpoints` pointing to the other router
- d) Choosing a higher `ROS_DOMAIN_ID`
- e) Setting `ROS_AUTOMATIC_DISCOVERY_RANGE=SUBNET`

<details>
<summary>Show correct answers</summary>
<br>
<strong>a, b, c</strong><br>
Static peers, the Discovery Server and Zenoh routers all replace multicast discovery with unicast connections. The domain ID only changes the ports, and <code>SUBNET</code> is the default range, which relies on multicast.
</details>

---

**6. Your laptop runs Jazzy and your robot runs Lyrical, both with Fast DDS and the same domain ID. You start the `demo_nodes_cpp` talker on the laptop and the `demo_nodes_cpp` listener on the robot. What happens?**

- a) It works, because the demo nodes never change
- b) The nodes discover each other, but the listener receives nothing, because the two demo nodes use different message types for `/chatter`
- c) The nodes don't discover each other at all
- d) It works only with Zenoh

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) The nodes discover each other, but the listener receives nothing, because the two demo nodes use different message types for /chatter</strong><br>
The Jazzy talker publishes <code>std_msgs/msg/String</code>, while the Lyrical listener subscribes to <code>example_interfaces/msg/String</code>, and <code>ros2 topic list -t</code> shows both types on <code>/chatter</code>. Communication between different distributions is not supported: run the same distribution everywhere, using Docker where needed.
</details>

---

## What's next

If you haven't written your own nodes yet, the "hello world" of ROS 2 is waiting for you: [ROS 2 Publisher and Subscriber in C++ and Python](/tutorials/ros2/ros2-publisher-subscriber/), inside the packages you learned to create in [ROS 2 Workspaces, Packages and colcon Explained](/tutorials/ros2/ros2-workspaces-packages-colcon/). Now that your nodes can also talk across machines, you can run the publisher on one computer and the subscriber on another.

**Happy robotics programming!** :robot:
