---
title: "ROS 2 Custom Messages, Services and Actions"
last_modified_at: 2026-12-19 00:38:59 +01:00
date: 2026-12-17 21:30:00 +01:00

short_title: "ROS 2 Custom Interfaces"
description: "How to create ROS 2 custom msg, srv and action files: field types, arrays, constants, std_msgs/Header, the CMakeLists.txt setup, and C++ and Python nodes."
excerpt: "Write your own .msg, .srv and .action files: every field type, arrays, defaults, constants and std_msgs/Header, then use them from C++ and Python nodes."
author: "Walter Lucetti"
index: 1087
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/ros2/ros2-custom-interfaces.jpg
  overlay_flip: true
  teaser: /assets/images/ros2/ros2-custom-interfaces.jpg
  og_image_alt: "ROS 2 logo above the title ROS 2 Custom Messages, Services and Actions, with msg, srv and action file icons"
  actions:
    - label: "<i class='fas fa-globe'></i> Official ROS 2 Website"
      url: "https://www.ros.org/"
      target: _blank
    - label: "<i class='fas fa-book'></i> ROS 2 Interfaces Docs"
      url: "https://docs.ros.org/en/jazzy/Concepts/Basic/About-Interfaces.html"
      target: _blank
layout: single
classes: single
categories:
  - "Tutorials"
tags:
  - "ROS 2"
  - "C++"
  - "Python"
  - "Topics, Services & Actions"
---

## Introduction

In the last two tutorials our nodes exchanged data with types that somebody else defined: `sensor_msgs/msg/Temperature` for the CPU temperature topic in [ROS 2 Publisher and Subscriber in C++ and Python](/tutorials/ros2/ros2-publisher-subscriber/), and `std_srvs/srv/Trigger` for the sensor check in [ROS 2 Services and Actions in C++ and Python](/tutorials/ros2/ros2-services-actions/). For the stress test action we also wrote a small type of our own, `StressTest.action`, keeping it to the bare minimum and promising a tutorial on the subject. This is that tutorial.

Sooner or later every robot needs data that no standard type describes well: the status of your motor controller, the result of a calibration, the detections of your own neural network. You can squeeze them into generic types, an array of numbers here, a string there, but then the type no longer tells what the data is, and every node has to know an unwritten convention to read it. A **custom interface** is a contract that says, field by field, what a message contains, and ROS 2 generates the C++ and Python code for it.

The running example continues the CPU monitoring theme of the previous tutorials. We define a `CpuStatus` message, with a timestamp, the load of each CPU core, the temperature and a severity level, and a `SetCpuLimits` service that changes the temperature thresholds at run time. Along the way we look at every building block that you can use in an interface definition.

By the end of this tutorial you will be able to:

- Find, inspect and reuse the standard interfaces before writing your own.
- Write `.msg`, `.srv` and `.action` files, choosing among all the **built-in field types**.
- Use fixed-size, unbounded and bounded **arrays**, bounded **strings**, **default values** and **constants**.
- Reuse existing types inside your own, in particular **`std_msgs/Header`**, and fill and read it correctly.
- Configure an interface package, and use its types from C++ and Python nodes.
- Fix the most common errors: types that can't be found, values out of range, and definitions that don't match.
- Understand, in an optional advanced section, how the build turns a definition into C++ and Python code, and how messages become bytes on the network.

## Prerequisites

1. **ROS 2 installed**: follow my [Install ROS 2 on Ubuntu: Jazzy, Lyrical and Humble](/tutorials/ros2/installing-ros2/) tutorial if needed. The code of this tutorial targets **Jazzy** and **Lyrical**; where the two distributions behave differently, I point it out.
2. **The workspace of the previous tutorials**, with the `my_cpp_pkg`, `my_py_pkg` and `my_interfaces` packages. `my_interfaces` was created in the section [Defining the action interface](/tutorials/ros2/ros2-services-actions/#defining-the-action-interface) of the services and actions tutorial: if you skipped it, follow that section first; it takes two minutes.
3. **The basics of topics and services**: what a publisher, a subscriber, a service server and a client are. The two previous tutorials cover all of it.

## What is a ROS 2 interface

In ROS 2, **interface** is the general name for the types that nodes exchange. There are three kinds, each defined in a plain text file with its own extension and folder:

| Kind    | File      | Folder    | Content                                           |
| ------- | --------- | --------- | ------------------------------------------------- |
| Message | `.msg`    | `msg/`    | A list of fields, sent on a topic                 |
| Service | `.srv`    | `srv/`    | A request and a response, separated by `---`      |
| Action  | `.action` | `action/` | A goal, a result and feedback, separated by `---` |

At build time, the `rosidl` tool chain reads these files and generates the code for every supported language: a C++ header, a Python module, and the type support that the middleware needs to serialize the data. You never write that code; you write the definition, and the build does the rest. This is also why two nodes written in different languages can talk to each other: both use code generated from the same definition.

Every interface has a full name made of three parts: the **package**, the **kind** and the **type name**, for example `sensor_msgs/msg/Temperature` or `my_interfaces/action/StressTest`. You use the full name on the command line and in code; inside an interface file, as we will see, the kind is left out.

### Look for a standard type first

Before writing a new interface, check whether a standard one already fits. Standard types are understood by tools like RViz, `ros2 bag` and Foxglove, and by the nodes of other people, without any extra work. The most useful packages are part of every ROS 2 installation:

| Package              | What it contains                      | Examples                                                                  |
| -------------------- | ------------------------------------- | ------------------------------------------------------------------------- |
| `std_msgs`           | The `Header` and a few basic types    | `Header`, `ColorRGBA`                                                     |
| `builtin_interfaces` | Time and duration                     | `Time`, `Duration`                                                        |
| `geometry_msgs`      | Points, poses, velocities, transforms | `Point`, `PoseStamped`, `Twist`, `TransformStamped`                       |
| `sensor_msgs`        | Data of common sensors                | `Image`, `PointCloud2`, `Imu`, `LaserScan`, `Temperature`, `BatteryState` |
| `nav_msgs`           | Navigation                            | `Odometry`, `Path`, `OccupancyGrid`                                       |
| `diagnostic_msgs`    | Health of hardware and software       | `DiagnosticArray`, `DiagnosticStatus`                                     |
| `std_srvs`           | Simple services                       | `Trigger`, `SetBool`, `Empty`                                             |

> :pushpin: **Note**: the basic types of `std_msgs`, like `std_msgs/msg/Float64` and `std_msgs/msg/String`, are deprecated as message types for real topics: a `Float64` tells nothing about what the number is. Use them only for quick tests.

Our `CpuStatus` message overlaps with `diagnostic_msgs/msg/DiagnosticStatus`, the standard way to report the health of a device, which also has `OK`, `WARN` and `ERROR` levels. In a real robot, consider publishing diagnostics with the `diagnostic_updater` package, so that tools like `rqt_robot_monitor` can show them. Here we write our own type because it's a good way to learn, and because a typed array of core loads is easier to use than the key and value string pairs of `DiagnosticStatus`.

### Inspecting interfaces from the command line

The `ros2 interface` command lists and shows every interface that your environment knows. Source your workspace first, so that the command also finds the types of `my_interfaces`:

```bash
cd ~/ros2_ws
source install/setup.bash

ros2 interface list                       # every interface, grouped by kind
ros2 interface package my_interfaces      # the interfaces of one package
ros2 interface packages                   # the packages that contain interfaces
ros2 interface show std_msgs/msg/Header   # the definition of a type
ros2 interface proto std_msgs/msg/Header  # a template of the values, in YAML
```

`ros2 interface show` prints the definition with its comments, and expands each nested type, indented under its field, so you see the whole structure at once:

```bash
$ ros2 interface show std_msgs/msg/Header
# Standard metadata for higher-level stamped data types.
# This is generally used to communicate timestamped data
# in a particular coordinate frame.

# Two-integer timestamp that is expressed as seconds and nanoseconds.
builtin_interfaces/Time stamp
	int32 sec
	uint32 nanosec

# Transform frame with which this data is associated.
string frame_id
```

`ros2 interface proto` is handy when you call a service or publish a message from the command line: it prints all the fields with their default values, in YAML between double quotes, ready to paste into a command and edit:

```bash
$ ros2 interface proto std_msgs/msg/Header
"stamp:
  sec: 0
  nanosec: 0
frame_id: ''
"
```

## Anatomy of an interface file

A message definition is a list of **fields**, one per line. Each field has a **type** and a **name**, and optionally a default value. Everything after a `#` is a comment:

```text
# Comments at the top describe the whole message
float64 temperature      # comments after a field describe the field
uint16 core_count
```

Comments are part of the interface: `ros2 interface show` prints them, and they are often the only documentation that the users of your type will read. Always write the **unit** of every physical value, and what a special value means, like 0 or NaN.

The type of a field can be:

- a **built-in type**, like `float64` or `string`;
- an **array** or a **bounded** version of a built-in type;
- **another interface**, like `std_msgs/Header` or `geometry_msgs/Point`, which becomes a nested structure.

Let's see them all.

### Built-in types

These are all the built-in types, with the type that they become in C++ and in Python:

| Type      | C++              | Python             | Values                                        |
| --------- | ---------------- | ------------------ | --------------------------------------------- |
| `bool`    | `bool`           | `bool`             | `true` or `false`                             |
| `byte`    | `unsigned char`  | `bytes` (length 1) | one byte of raw data                          |
| `char`    | `uint8_t`        | `int`              | 0 to 255                                      |
| `int8`    | `int8_t`         | `int`              | -128 to 127                                   |
| `uint8`   | `uint8_t`        | `int`              | 0 to 255                                      |
| `int16`   | `int16_t`        | `int`              | -32,768 to 32,767                             |
| `uint16`  | `uint16_t`       | `int`              | 0 to 65,535                                   |
| `int32`   | `int32_t`        | `int`              | about ±2.1 billion                            |
| `uint32`  | `uint32_t`       | `int`              | 0 to about 4.3 billion                        |
| `int64`   | `int64_t`        | `int`              | about ±9.2 × 10<sup>18</sup>                  |
| `uint64`  | `uint64_t`       | `int`              | 0 to about 1.8 × 10<sup>19</sup>              |
| `float32` | `float`          | `float`            | single precision, about 7 significant digits  |
| `float64` | `double`         | `float`            | double precision, about 15 significant digits |
| `string`  | `std::string`    | `str`              | text, UTF-8                                   |
| `wstring` | `std::u16string` | `str`              | text, UTF-16                                  |

A few things are worth knowing about them.

- **By default, neither C++ nor Python checks the values.** In C++, `msg.core_count = 70000` compiles, with a warning at most, and the value silently wraps to 4464, which is what the subscribers receive. Python doesn't check either: the generated code can check every assignment, but on Jazzy and Lyrical the checks are off by default, for speed, and the value wraps the same way when the message is published. Turn them on while you develop with the environment variable `ROS_PYTHON_CHECK_FIELDS=1`: the same assignment then raises `AssertionError: The 'core_count' field must be an unsigned integer in [0, 65535]`. Either way, choose types that hold every value that your data can take.
- **`byte` and `char` are both 8-bit unsigned values in C++**. Use `byte`, or arrays of `uint8`, for raw binary data. `char` is a leftover from ROS 1: despite its name, it isn't a character, and in Python it's a plain `int`. To send text, use `string`.
- **`string` versus `wstring`**: `string` holds UTF-8 text, so it can already contain any character, accents and emoji included. You almost never need `wstring`.
- **`float32` or `float64`?** Use `float64` for values that need precision, like positions, times and anything you integrate; `float32` for large arrays where precision matters less than size, like point clouds or per-core loads. Floating-point fields can hold `NaN` and infinity, which many standard types use to say "unknown" or "out of range": if you do the same, write it in the comment.
- **There is no time type among the built-in types.** In ROS 1, `time` and `duration` were built-in types; in ROS 2 they are messages of the `builtin_interfaces` package, which you use like any other nested type: `builtin_interfaces/Time` and `builtin_interfaces/Duration`. Both have an `int32 sec` and a `uint32 nanosec` field.

### Arrays and bounded types

Every built-in type, and every nested type, can be used as an array. There are three kinds of arrays, and strings can be bounded too:

| Syntax         | Kind                                                                              | C++                                           | Python                                             |
| -------------- | --------------------------------------------------------------------------------- | --------------------------------------------- | -------------------------------------------------- |
| `float32[]`    | Unbounded array: any length                                                       | `std::vector<float>`                          | `array.array` for numbers, `list` for the others   |
| `float32[4]`   | Fixed-size array: exactly 4 elements                                              | `std::array<float, 4>`                        | `numpy.ndarray` for numbers, `list` for the others |
| `float32[<=4]` | Bounded array: up to 4 elements                                                   | `rosidl_runtime_cpp::BoundedVector<float, 4>` | `array.array` for numbers, `list` for the others   |
| `string<=32`   | Bounded string: up to 32 characters (bytes in C++, so fewer if they aren't ASCII) | `std::string`                                 | `str`                                              |

You can combine them: `string<=32[<=8]` is an array of up to 8 strings, each of up to 32 characters. This example shows every combination:

```text
int32[] unbounded_integer_array
int32[5] five_integers_array
int32[<=5] up_to_five_integers_array

string string_of_unbounded_size
string<=10 up_to_ten_characters_string

string[<=5] up_to_five_unbounded_strings
string<=10[] unbounded_array_of_strings_up_to_ten_characters_each
string<=10[<=5] up_to_five_strings_up_to_ten_characters_each
```

How to choose:

- **Unbounded arrays** are the normal choice: the core loads of a CPU, the points of a path, the detections in an image. The number of elements is sent with the data.
- **Fixed-size arrays** are for data whose size never changes and is part of its meaning: the 9 elements of a 3×3 covariance matrix (`float64[9] orientation_covariance` in `sensor_msgs/msg/Imu`), the 4 corners of a rectangle. In C++, `std::array` fixes the length; Python checks it only with `ROS_PYTHON_CHECK_FIELDS=1`.
- **Bounded arrays and strings** say that the data can't be longer than a limit. They matter mostly for real-time and embedded systems, like micro-ROS on a microcontroller, where all the memory must be allocated in advance: a bound lets the middleware size the buffers. On a normal computer, they are rarely needed.

> :warning: **WARNING**: by default, nothing enforces the bounds. A bounded string is a plain `std::string` in C++, and Python checks the bound only with `ROS_PYTHON_CHECK_FIELDS=1`. With Fast DDS, the default middleware of Jazzy and Lyrical, a node that writes 65 characters in a `string<=64` field publishes them without any error, and the subscribers receive all 65. A bound is a promise that your code must keep.

In Python, arrays of numbers aren't plain lists, for speed. You can still assign a list, which is converted for you, and use the field like a list: `len()`, indexing, `for` loops and `max()` all work.

```python
msg.core_load = [12.5, 30.0, 7.25, 99.0]   # converted to array.array('f')
busiest = max(msg.core_load)
```

### Default values

A field can have a **default value**, written after the name. A new message starts with the default values; the fields without one start at zero, `false`, an empty string or an empty array, and a fixed-size array starts full of zeros.

```text
uint8 x 42
int16 y -2000
string full_name "John Doe"
int32[] samples [-200, -100, 0, 100, 200]
```

- String values must be in single `'` or double `"` quotes. Backslash sequences are interpreted: `\"` is a quote and `\t` a tab, but `\n` breaks the build, so avoid it.
- Default values aren't supported for nested types, like a `std_msgs/Header`.

Defaults are especially useful in **service requests**: a client can fill only the fields that it cares about, and the server receives sensible values for the others. We will use this in our `SetCpuLimits` service.

### Constants

A **constant** looks like a field with a default value, but with an `=` sign, and its name in UPPERCASE.

Constants aren't sent with the message: they become constants of the generated class, `CpuStatus::LEVEL_WARN` in C++ and `CpuStatus.LEVEL_WARN` in Python. Use them to give names to the values of a field, like an `enum`. ROS 2 interfaces have no real enumeration type, so the convention is an integer field, usually a `uint8`, with constants for its values, and a comment that tells which constants the field uses:

```text
uint8 LEVEL_OK=0
uint8 LEVEL_WARN=1
uint8 LEVEL_ERROR=2
string DEFAULT_FRAME="cpu"

uint8 level    # one of the LEVEL_* constants
```

Constants can be only of built-in types, not arrays.

### Naming rules

The generators are strict about names, and the error messages aren't always clear, so it's worth knowing the rules:

- **Type names**, which are the file names, are in *CamelCase*, start with an uppercase letter, and contain only letters and digits: `CpuStatus.msg`, not `cpu_status.msg` or `CPU-Status.msg`. The generated C++ header uses the *snake_case* version of the name: `CpuStatus` becomes `my_interfaces/msg/cpu_status.hpp`.
- **Field names** contain only lowercase letters, digits and underscores; they start with a letter, and they must not end with an underscore or contain two underscores in a row: `core_load`, not `coreLoad`, `CoreLoad` or `core__load`.
- **Constant names** are UPPERCASE: `LEVEL_OK`.
- Avoid field names that are keywords in C++ or Python, like `class`, `delete`, `from` or `lambda`.

### Services and actions

A `.srv` file is two message definitions separated by `---`: the **request** and the **response**. Everything we saw for messages applies to both parts, constants and defaults included. Here is a short version of our `SetCpuLimits` service:

```text
# Request
float64 warn_temperature 70.0
---
# Response
bool success
string message
```

A `.action` file is three message definitions separated by `---`, always in this order: the **goal**, the **result** and the **feedback**. We wrote one in [the previous tutorial](/tutorials/ros2/ros2-services-actions/#defining-the-action-interface):

```text
# Goal: how long to keep all the CPU cores busy
float64 duration          # seconds
---
# Result
float64 max_temperature   # highest CPU temperature measured, in degrees Celsius
float64 elapsed           # how long the test actually ran, in seconds
---
# Feedback
float64 temperature       # current CPU temperature, in degrees Celsius
float64 elapsed           # seconds since the test started
```

From these files, ROS 2 generates more than one type. For the service `SetCpuLimits`, you use `SetCpuLimits::Request` and `SetCpuLimits::Response` in C++, and `SetCpuLimits.Request` and `SetCpuLimits.Response` in Python. For the action `StressTest`, you get `StressTest::Goal`, `StressTest::Result` and `StressTest::Feedback`, plus the types of the hidden services and topics that implement the action.

## Using existing types in your interfaces

A field can have the type of another message: the nested message becomes a structure inside yours. This is how standard types are built: `geometry_msgs/msg/PoseStamped` is a `std_msgs/Header` plus a `geometry_msgs/Pose`, which in turn is a `geometry_msgs/Point` plus a `geometry_msgs/Quaternion`.

In an interface file, you write the type of a nested message as **package/TypeName**, without the `msg` part of the full name:

```text
std_msgs/Header header
geometry_msgs/Point position
builtin_interfaces/Duration timeout
```

For a message of the **same package**, you write only the type name, without the package: in a `.srv` file of `my_interfaces`, `CpuStatus status` refers to `my_interfaces/msg/CpuStatus`. Only messages can be nested: a service or an action can't be a field.

Every package that you use in a definition must be declared as a dependency of the interface package, in two places. We will do it for our package in a moment:

- in `CMakeLists.txt`, with `find_package()`, and in the `DEPENDENCIES` of `rosidl_generate_interfaces()`;
- in `package.xml`, with a `<depend>` tag.

### The std_msgs/Header

The most reused type of all is `std_msgs/Header`, which we saw with `ros2 interface show` above. It has two fields:

- **`stamp`**, of type `builtin_interfaces/Time`: **when the data was measured**, in seconds and nanoseconds. Not when the message was created or published: the time of the measurement. A camera driver, for example, stamps an image with the time of the exposure, even if the image is published 30 ms later, after it has been processed.
- **`frame_id`**, a `string`: **where the data was measured**, the name of the coordinate frame of the sensor, like `base_link`, `imu_link` or `left_camera_frame`. TF2 uses it to transform the data into other frames, and RViz uses it to draw the data in the right place.

Add a header to every message that carries a measurement. By convention it's the first field and it's called `header`, and the type name of a message with a header often ends with `Stamped`, like `PoseStamped`. With a header, a subscriber can:

- know how old the data is, and discard data that is too old;
- match data from different sensors measured at the same time, for example with the `message_filters` package;
- replay a bag file and process the data at the right times;
- transform the data with TF2 at the time of the measurement, which matters on a moving robot.

> :bulb: **Tip**: why are there both `Pose` and `PoseStamped`? The plain types of `geometry_msgs`, like `Point`, `Pose`, `Twist` or `Transform`, have no header: they are building blocks, made to be nested in other messages. Each one has a `Stamped` twin that wraps it with a header, for when it travels alone on a topic: `PoseStamped` is just a `header` plus a `pose` field. Keeping the two apart avoids repeating the header where it isn't needed: `PoseArray` has one header for all its `Pose` elements, measured at the same time in the same frame, while `nav_msgs/Path` is an array of `PoseStamped`, because each pose of a path has its own time. Types that always carry a measurement, like `sensor_msgs/Image` or `sensor_msgs/Imu`, have a header but no suffix: there is no plain twin to tell them apart from. Follow the same convention for your own types: when you publish a plain type on a topic, prefer its `Stamped` version, so that subscribers know when and where the data was measured.

> :pushpin: **Note**: if you come from ROS 1, note that the `Header` of ROS 2 no longer has a `seq` field. The middleware has its own sequence numbers, and a counter in every message was rarely useful.

Filling the header takes two lines. In C++, inside a node:

```cpp
msg.header.stamp = now();         // the time of the node clock, as a builtin_interfaces::msg::Time
msg.header.frame_id = "cpu";
```

In Python:

```python
msg.header.stamp = self.get_clock().now().to_msg()
msg.header.frame_id = 'cpu'
```

Always take the time from the **clock of the node**, `now()` in C++ or `get_clock().now()` in Python, not from the clock of the computer: the node clock follows the simulation time when the `use_sim_time` parameter is set, so the same code works on the robot, in Gazebo, and with a bag file played with `ros2 bag play --clock`. A driver whose hardware gives its own timestamps converts them to the time of the node clock.

Reading the header is the other half. To compute the age of the data, convert the stamp back to a time of the node clock, and subtract it from the current time. In C++:

```cpp
const rclcpp::Duration age = now() - rclcpp::Time(msg.header.stamp);
```

In Python:

```python
from rclpy.time import Time

age = self.get_clock().now() - Time.from_msg(msg.header.stamp)
```

The ZED ROS 2 Wrapper that I maintain follows these rules: every image, depth map, point cloud and IMU message has a header, stamped with the time of the exposure or of the IMU sample, and a `frame_id` that matches the frames of the camera model in TF2.

## The example: a CPU status monitor

Now we put everything together. We define two interfaces in `my_interfaces`:

- **`CpuStatus.msg`**: the status of the CPU, with a header, the number of cores, the load of each core, the temperature, a severity level with its constants, and a short text.
- **`SetCpuLimits.srv`**: a service that changes the temperature thresholds of the levels. Its request has default values, and its response contains a `CpuStatus`, nested from the same package.

Then we write two nodes:

- **`cpu_status_publisher`**, in C++, publishes a `CpuStatus` once per second on the `cpu_status` topic, and offers the `set_cpu_limits` service.
- **`cpu_status_monitor`**, in Python, subscribes to the topic, logs each status at the level that matches its severity, and uses the header to compute the age of the data.

### Defining the interfaces

Create the folders for messages and services in the interface package:

```bash
cd ~/ros2_ws/src/my_interfaces
mkdir -p msg srv
```

Create the file `~/ros2_ws/src/my_interfaces/msg/CpuStatus.msg`:

```text
# Status of the CPU of the robot computer

# Severity levels
uint8 LEVEL_OK=0
uint8 LEVEL_WARN=1
uint8 LEVEL_ERROR=2

std_msgs/Header header     # time of the measurement; frame_id is "cpu"
uint16 core_count          # number of online CPU cores
float32[] core_load        # load of each online core, from 0.0 to 100.0 percent; empty if the number of cores just changed
float64 temperature        # CPU temperature, in degrees Celsius; NaN if it can't be read
uint8 level 0              # one of the LEVEL_* constants
string<=64 message         # short description of the level, for humans
```

In a few lines, it uses most of what we have seen: three constants used as an enumeration, a nested `std_msgs/Header`, a `uint16` for a value that is never negative and never above a few hundred, an unbounded `float32` array whose size depends on the computer, a `float64` that uses `NaN` for "unknown", a default value, and a bounded string. Each comment gives the unit or the meaning of the special values.

Create the file `~/ros2_ws/src/my_interfaces/srv/SetCpuLimits.srv`:

```text
# Changes the temperature thresholds of the CPU status levels

# Request: the new thresholds, in degrees Celsius
float64 warn_temperature 70.0    # from this temperature, the level is LEVEL_WARN
float64 error_temperature 85.0   # from this temperature, the level is LEVEL_ERROR
---
# Response
bool success          # false if the thresholds are not valid, and nothing changed
string message        # why the request failed, or a confirmation
CpuStatus status      # the last CPU status, with its level computed with the current thresholds
```

`CpuStatus` has no package name: it's in the same package as the service.

### Configuring the interface package

Open `~/ros2_ws/src/my_interfaces/CMakeLists.txt`. In the services and actions tutorial we added the generator and the action; now add `std_msgs`, which `CpuStatus` uses, and the two new files:

```cmake
find_package(rosidl_default_generators REQUIRED)
find_package(std_msgs REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/CpuStatus.msg"
  "srv/SetCpuLimits.srv"
  "action/StressTest.action"
  DEPENDENCIES std_msgs
)
```

The `DEPENDENCIES` list contains every package whose types appear in our definitions. `my_interfaces` itself doesn't need to be listed: types of the same package are always found. Then declare the dependency in `~/ros2_ws/src/my_interfaces/package.xml`, after the `buildtool_depend` lines:

```xml
  <buildtool_depend>ament_cmake</buildtool_depend>
  <buildtool_depend>rosidl_default_generators</buildtool_depend>

  <depend>std_msgs</depend>

  <exec_depend>rosidl_default_runtime</exec_depend>
```

It's a `<depend>`, not only a build or run dependency, because the generated code of `my_interfaces` includes the code of `std_msgs` both to build and to run. Build the package, and check the result:

```bash
cd ~/ros2_ws
colcon build --packages-select my_interfaces
source install/setup.bash

ros2 interface package my_interfaces
ros2 interface show my_interfaces/srv/SetCpuLimits
```

```bash
$ ros2 interface package my_interfaces
my_interfaces/srv/SetCpuLimits
my_interfaces/action/StressTest
my_interfaces/msg/CpuStatus

$ ros2 interface show my_interfaces/srv/SetCpuLimits
# Changes the temperature thresholds of the CPU status levels

# Request: the new thresholds, in degrees Celsius
float64 warn_temperature 70.0    # from this temperature, the level is LEVEL_WARN
float64 error_temperature 85.0   # from this temperature, the level is LEVEL_ERROR
---
# Response
bool success          # false if the thresholds are not valid, and nothing changed
string message        # why the request failed, or a confirmation
CpuStatus status      # the last CPU status, with its level computed with the current thresholds
	uint8 LEVEL_OK=0
	uint8 LEVEL_WARN=1
	uint8 LEVEL_ERROR=2
	std_msgs/Header header     #
		builtin_interfaces/Time stamp
			int32 sec
			uint32 nanosec
		string frame_id
	uint16 core_count          #
	float32[] core_load        #
	float64 temperature        #
	uint8 level 0              #
	string<=64 message         #
```

`ros2 interface show` expands the nested `CpuStatus` inside the response, and the `Header` inside it, but it removes their comments, leaving a bare `#`: only the comments of the type that you asked for are printed. Add `--all-comments` to see the comments of the nested types too, or `--no-comments` to see only the structure.

## The C++ publisher and service server

Create the file `~/ros2_ws/src/my_cpp_pkg/src/cpu_status_publisher.cpp`:

```cpp
#include <algorithm>
#include <cctype>
#include <chrono>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <limits>
#include <memory>
#include <sstream>
#include <string>
#include <vector>

#include "my_interfaces/msg/cpu_status.hpp"
#include "my_interfaces/srv/set_cpu_limits.hpp"
#include "rclcpp/rclcpp.hpp"

using namespace std::chrono_literals;
using my_interfaces::msg::CpuStatus;
using my_interfaces::srv::SetCpuLimits;

// Returns the first word of a text file, or an empty string if it cannot be read
std::string read_word(const std::filesystem::path & file)
{
  std::ifstream stream(file);
  std::string word;
  stream >> word;
  return word;
}

// Returns the file that reports the CPU temperature, or an empty path if there is none
std::filesystem::path find_cpu_temperature_file()
{
  std::error_code error;
  // Intel and AMD CPUs: the coretemp and k10temp hardware monitoring drivers
  for (const auto & entry : std::filesystem::directory_iterator("/sys/class/hwmon", error)) {
    const std::string name = read_word(entry.path() / "name");
    if (name == "coretemp" || name == "k10temp") {
      return entry.path() / "temp1_input";
    }
  }
  // NVIDIA Jetson and Raspberry Pi: the CPU thermal zone
  for (const auto & entry : std::filesystem::directory_iterator("/sys/class/thermal", error)) {
    const std::string type = read_word(entry.path() / "type");
    if (type == "cpu-thermal" || type == "CPU-therm") {
      return entry.path() / "temp";
    }
  }
  return {};
}

// Time spent by one CPU core since boot, in units of USER_HZ
struct CoreTimes
{
  double busy = 0.0;
  double total = 0.0;
};

// Reads the times of each online core from the "cpu0", "cpu1", ... lines of /proc/stat
std::vector<CoreTimes> read_core_times()
{
  std::vector<CoreTimes> cores;
  std::ifstream stat("/proc/stat");
  std::string line;
  while (std::getline(stat, line)) {
    // The "cpu" line is the sum of all the cores: skip it, and stop after the last core
    if (line.rfind("cpu", 0) != 0) {
      break;
    }
    if (line.size() < 4 || !std::isdigit(static_cast<unsigned char>(line[3]))) {
      continue;
    }
    std::istringstream fields(line);
    std::string name;
    double user = 0, nice = 0, system = 0, idle = 0, iowait = 0, irq = 0, softirq = 0, steal = 0;
    fields >> name >> user >> nice >> system >> idle >> iowait >> irq >> softirq >> steal;
    CoreTimes times;
    times.total = user + nice + system + idle + iowait + irq + softirq + steal;
    times.busy = times.total - idle - iowait;
    cores.push_back(times);
  }
  return cores;
}

class CpuStatusPublisher : public rclcpp::Node
{
public:
  CpuStatusPublisher()
  : Node("cpu_status_publisher")
  {
    _temperature_file = find_cpu_temperature_file();
    if (_temperature_file.empty()) {
      RCLCPP_WARN(get_logger(), "No CPU temperature sensor found");
    }
    _previous_times = read_core_times();

    _publisher = create_publisher<CpuStatus>("cpu_status", 10);
    _service = create_service<SetCpuLimits>(
      "set_cpu_limits",
      [this](const std::shared_ptr<SetCpuLimits::Request> request,
      std::shared_ptr<SetCpuLimits::Response> response) {set_limits(*request, *response);});
    _timer = create_wall_timer(1s, [this]() {publish_status();});
  }

private:
  void publish_status()
  {
    CpuStatus msg;
    msg.header.stamp = now();
    msg.header.frame_id = "cpu";

    // The load of a core is the fraction of busy time since the previous measurement
    const auto times = read_core_times();
    msg.core_count = static_cast<uint16_t>(times.size());
    if (times.size() == _previous_times.size()) {
      for (size_t i = 0; i < times.size(); ++i) {
        const double total = times[i].total - _previous_times[i].total;
        const double busy = times[i].busy - _previous_times[i].busy;
        const double load = total > 0.0 ? 100.0 * busy / total : 0.0;
        msg.core_load.push_back(static_cast<float>(std::clamp(load, 0.0, 100.0)));
      }
    }
    _previous_times = times;

    msg.temperature = read_temperature();
    classify(msg);

    _publisher->publish(msg);
    _last_status = msg;
  }

  // Returns the CPU temperature in degrees Celsius, or NaN if it cannot be read
  double read_temperature() const
  {
    std::ifstream file(_temperature_file);
    long millidegrees = 0;
    if (_temperature_file.empty() || !(file >> millidegrees)) {
      return std::numeric_limits<double>::quiet_NaN();
    }
    return millidegrees / 1000.0;
  }

  // Sets the level and the message of a status from its temperature and the current thresholds
  void classify(CpuStatus & msg) const
  {
    if (std::isnan(msg.temperature)) {
      msg.level = CpuStatus::LEVEL_ERROR;
      msg.message = "Cannot read the CPU temperature";
    } else if (msg.temperature >= _error_temperature) {
      msg.level = CpuStatus::LEVEL_ERROR;
      msg.message = "CPU too hot";
    } else if (msg.temperature >= _warn_temperature) {
      msg.level = CpuStatus::LEVEL_WARN;
      msg.message = "CPU hot";
    } else {
      msg.level = CpuStatus::LEVEL_OK;
      msg.message = "OK";
    }
  }

  void set_limits(const SetCpuLimits::Request & request, SetCpuLimits::Response & response)
  {
    if (!std::isfinite(request.warn_temperature) || !std::isfinite(request.error_temperature) ||
      request.warn_temperature >= request.error_temperature)
    {
      response.success = false;
      response.message = "warn_temperature must be a number lower than error_temperature";
    } else {
      _warn_temperature = request.warn_temperature;
      _error_temperature = request.error_temperature;
      response.success = true;
      response.message = "Thresholds updated";
      RCLCPP_INFO(
        get_logger(), "New thresholds: warn %.1f °C, error %.1f °C",
        _warn_temperature, _error_temperature);
    }
    response.status = _last_status;
    classify(response.status);
  }

  std::filesystem::path _temperature_file;
  std::vector<CoreTimes> _previous_times;
  CpuStatus _last_status;
  double _warn_temperature = 70.0;
  double _error_temperature = 85.0;

  rclcpp::Publisher<CpuStatus>::SharedPtr _publisher;
  rclcpp::Service<SetCpuLimits>::SharedPtr _service;
  rclcpp::TimerBase::SharedPtr _timer;
};

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<CpuStatusPublisher>());
  rclcpp::shutdown();
  return 0;
}
```

The structure is the same as that of the temperature publisher and the service server of the previous tutorials, and `read_word()` and `find_cpu_temperature_file()` come unchanged from the publisher and subscriber tutorial. Let's focus on how the custom types are used.

- **The include files** are named after the types in *snake_case*, under the kind: `my_interfaces/msg/cpu_status.hpp` and `my_interfaces/srv/set_cpu_limits.hpp`. The `using` declarations save typing `my_interfaces::msg::` every time.
- **The fields of the message are plain C++ members**: `msg.core_count` is a `uint16_t`, `msg.core_load` is a `std::vector<float>`, filled with `push_back()`, and `msg.message` is a `std::string`. The nested header is a member too, and its fields are reached with a second dot: `msg.header.frame_id`.
- **The constants** are static members of the class: `CpuStatus::LEVEL_WARN`. Compare the level with the constants, never with the numbers.
- **A new `CpuStatus` starts with the default values**: `level` is 0 because the definition says so, the other numbers are 0, and the strings and the array are empty.
- **`static_cast<uint16_t>(times.size())`** makes the conversion from `size_t` explicit. As we saw, C++ doesn't check the range of the fields: the type was chosen so that the value always fits.
- **The service response contains a `CpuStatus`**, which is assigned like any other variable: `response.status = _last_status`. The level is then computed again with the new thresholds, but the header is kept as it is: the stamp still says when the data was measured, not when the response was sent.
- **The load is computed from `/proc/stat`**, which gives the time that each online core has spent in each state since boot. The load is the busy fraction of the time between two measurements; the constructor takes the first measurement, so the first message already has a load for each core. On a Jetson, cores can go offline to save power: when the number of online cores changes, the node publishes an empty array once instead of comparing different cores, as the comment of the field says. The position in the array is the position among the online cores, not the number of the CPU.

### Building and running the C++ node

`my_cpp_pkg` already depends on `my_interfaces`, from the previous tutorial, so `package.xml` doesn't change. Add the executable to `~/ros2_ws/src/my_cpp_pkg/CMakeLists.txt`, after the other `add_executable()` commands, and add it to the `install()` command:

```cmake
add_executable(cpu_status_publisher src/cpu_status_publisher.cpp)
target_link_libraries(cpu_status_publisher ${rclcpp_TARGETS} ${my_interfaces_TARGETS})

install(TARGETS
  # ... the executables of the previous tutorials
  cpu_status_publisher
  DESTINATION lib/${PROJECT_NAME})
```

Note that the node links only `my_interfaces`, not `std_msgs`, even though it fills a `std_msgs/Header`: the dependency of `my_interfaces` on `std_msgs` is exported, and comes with it. Build and run:

```bash
cd ~/ros2_ws
colcon build --symlink-install --packages-select my_interfaces my_cpp_pkg
source install/setup.bash
ros2 run my_cpp_pkg cpu_status_publisher
```

In a second terminal, look at the messages:

```bash
source ~/ros2_ws/install/setup.bash
ros2 topic echo /cpu_status
```

```text
header:
  stamp:
    sec: 1797539193
    nanosec: 835593613
  frame_id: cpu
core_count: 12
core_load:
- 28.431371688842773
- 18.085105895996094
- 17.346939086914062
- 12.121212005615234
- 12.371133804321289
- 8.08080768585205
- 19.191919326782227
- 8.0
- 15.306122779846191
- 9.0
- 26.26262664794922
- 38.38383865356445
temperature: 39.625
level: 0
message: OK
---
```

`ros2 topic echo` knows how to print our type because it imports the Python code generated for `my_interfaces`, which is why the terminal must source the workspace. Add `--once` to print a single message, or `--field core_load` to print only one field.

## The Python monitor

Create the file `~/ros2_ws/src/my_py_pkg/my_py_pkg/cpu_status_monitor.py`:

```python
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time

from my_interfaces.msg import CpuStatus


class CpuStatusMonitor(Node):

    def __init__(self):
        super().__init__('cpu_status_monitor')
        self._subscription = self.create_subscription(
            CpuStatus, 'cpu_status', self.status_callback, 10)

    def status_callback(self, msg):
        # Age of the data: the current time minus the time of the measurement
        age = self.get_clock().now() - Time.from_msg(msg.header.stamp)
        busiest = max(msg.core_load, default=0.0)
        text = (f'{msg.message}: {msg.temperature:.1f} °C, '
                f'busiest of {msg.core_count} cores at {busiest:.0f} %, '
                f'measured {age.nanoseconds / 1e6:.1f} ms ago')

        if msg.level == CpuStatus.LEVEL_ERROR:
            self.get_logger().error(text)
        elif msg.level == CpuStatus.LEVEL_WARN:
            self.get_logger().warning(text)
        else:
            self.get_logger().info(text)


def main(args=None):
    rclpy.init(args=args)
    node = CpuStatusMonitor()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
```

- **`from my_interfaces.msg import CpuStatus`**: in Python, each kind is a module of the package, and the type is a class of the module, with its original *CamelCase* name.
- **The constants are class attributes**: `CpuStatus.LEVEL_ERROR`.
- **`msg.core_load` is an `array.array`**, but `max()` works on it as on a list. `default=0.0` handles an empty array.
- **`Time.from_msg(msg.header.stamp)`** converts the `builtin_interfaces/Time` of the header into a time of the node clock; subtracting it from `now()` gives a `Duration`, whose `nanoseconds` we convert to milliseconds. On a single computer the age is about a millisecond: the time to serialize the message, deliver it, and call the Python callback. When the publisher runs on another computer, the age also includes the difference between the two clocks, which is why the clocks of a multi-machine system must be synchronized, as explained in [ROS 2 on Multiple Machines](/tutorials/ros2/ros2-multi-machine-networking/#synchronize-the-clocks).

`my_py_pkg` also depends on `my_interfaces`, from the previous tutorial. Declare the new executable in the `entry_points` of `~/ros2_ws/src/my_py_pkg/setup.py`:

```python
    entry_points={
        'console_scripts': [
            'hello_node = my_py_pkg.hello_node:main',
            # ... the executables of the previous tutorials
            'cpu_status_monitor = my_py_pkg.cpu_status_monitor:main',
        ],
    },
```

Build and run it while the C++ publisher is running:

```bash
cd ~/ros2_ws
colcon build --symlink-install --packages-select my_py_pkg
source install/setup.bash
ros2 run my_py_pkg cpu_status_monitor
```

```text
[INFO] [1797539667.442317986] [cpu_status_monitor]: OK: 46.2 °C, busiest of 12 cores at 54 %, measured 1.4 ms ago
[INFO] [1797539668.391304809] [cpu_status_monitor]: OK: 45.4 °C, busiest of 12 cores at 17 %, measured 1.2 ms ago
[INFO] [1797539669.391681455] [cpu_status_monitor]: OK: 44.5 °C, busiest of 12 cores at 19 %, measured 1.4 ms ago
[INFO] [1797539670.391934053] [cpu_status_monitor]: OK: 43.8 °C, busiest of 12 cores at 13 %, measured 1.5 ms ago
```

## Calling the service with default values

The `SetCpuLimits` request has default values, so a client can send only the thresholds that it wants to change. To see the monitor switch to warnings, lower only the warning threshold, below the temperature of your CPU. 30 °C is low enough for almost every computer:

```bash
ros2 service call /set_cpu_limits my_interfaces/srv/SetCpuLimits "{warn_temperature: 30.0}"
```

```text
requester: making request: my_interfaces.srv.SetCpuLimits_Request(warn_temperature=30.0, error_temperature=85.0)

response:
my_interfaces.srv.SetCpuLimits_Response(success=True, message='Thresholds updated', status=my_interfaces.msg.CpuStatus(header=std_msgs.msg.Header(stamp=builtin_interfaces.msg.Time(sec=1797539671, nanosec=388517423), frame_id='cpu'), core_count=12, core_load=[16.32653045654297, 8.247422218322754, 6.060606002807617, 2.0, 5.0, 2.97029709815979, 7.0, 0.0, 5.0505051612854, 2.0, 23.46938705444336, 42.85714340209961], temperature=43.125, level=1, message='CPU hot'))
```

The request contains `error_temperature=85.0`, the default value of the definition, even though we didn't write it. The response contains the nested `CpuStatus`, header included, with its level recomputed from the new thresholds: `level=1`, which is `LEVEL_WARN`. Starting with the next message, the monitor logs warnings:

```text
[WARN] [1797539672.391194187] [cpu_status_monitor]: CPU hot: 42.5 °C, busiest of 12 cores at 70 %, measured 1.3 ms ago
[WARN] [1797539673.391753394] [cpu_status_monitor]: CPU hot: 42.0 °C, busiest of 12 cores at 20 %, measured 1.4 ms ago
```

Now send invalid thresholds:

```bash
ros2 service call /set_cpu_limits my_interfaces/srv/SetCpuLimits "{warn_temperature: 90.0}"
```

The server answers with `success=False`, because 90 °C is not lower than the default error threshold of 85 °C. Without defaults, the missing `error_temperature` would be 0, and every request that sets only the warning threshold would fail: defaults make a service easier to use, and safer.

> :bulb: **TIP**: `ros2 interface proto my_interfaces/srv/SetCpuLimits` prints the request with these defaults, ready to paste into the command.

## Custom actions

Everything in this tutorial works the same way in `.action` files. The goal, the result and the feedback can use every built-in type, arrays, defaults, constants and nested messages. For example, the stress test of the previous tutorial could use a standard duration for its goal, and send the whole CPU status as feedback:

```text
# Goal
builtin_interfaces/Duration duration   # how long to keep all the CPU cores busy
---
# Result
float64 max_temperature                # highest CPU temperature measured, in degrees Celsius
---
# Feedback
CpuStatus status                       # current CPU status
```

With this definition, `builtin_interfaces` would go in the `DEPENDENCIES` of `rosidl_generate_interfaces()` and in `package.xml`, like `std_msgs`, and the nodes of the previous tutorial would need small changes. I keep the original `StressTest.action` here, so that its tutorial still works as written, but making the change is a good exercise.

## Advanced: from the definition to the code

> :pushpin: **Note**: you don't need this section to use custom interfaces. Read it if you want to know what happens when you build an interface package, or when a build error points to a generated file that you never wrote.

When colcon builds `my_interfaces`, the single line `rosidl_generate_interfaces()` starts a chain of tools called **rosidl** (ROS Interface Definition Language). It runs in four stages.

{% include figure popup=true image_path="/assets/images/tutorials/ros2_custom_interfaces/rosidl-pipeline.svg" alt="The rosidl pipeline: the .msg, .srv and .action files of my_interfaces go through rosidl_adapter, which writes .idl files, and rosidl_parser; the C, C++, Python and type description generators and the static, introspection and dispatcher type supports produce the headers in include/, the Python modules in site-packages/, the JSON descriptions in share/ and the shared libraries in lib/ of the install folder" caption="What rosidl_generate_interfaces() runs when colcon builds an interface package: each definition goes through the adapter and the parser, then every generator and type support writes its part of the install folder." %}

### 1. From .msg to .idl: the adapter

ROS 2 doesn't really use the `.msg`, `.srv` and `.action` formats internally. The first tool, `rosidl_adapter`, translates each file into **IDL**, the Interface Definition Language of the OMG standard that DDS is built on. You find the result in the `build` folder of the workspace, at `build/my_interfaces/rosidl_adapter/my_interfaces/msg/CpuStatus.idl`. Our message becomes:

```idl
// generated from rosidl_adapter/resource/msg.idl.em
// with input from my_interfaces/msg/CpuStatus.msg
// generated code does not contain a copyright notice

#include "std_msgs/msg/Header.idl"

module my_interfaces {
  module msg {
    module CpuStatus_Constants {
      @verbatim (language="comment", text=
        "Severity levels")
      const uint8 LEVEL_OK = 0;
      const uint8 LEVEL_WARN = 1;
      const uint8 LEVEL_ERROR = 2;
    };
    @verbatim (language="comment", text=
      "Status of the CPU of the robot computer")
    struct CpuStatus {
      @verbatim (language="comment", text=
        "time of the measurement; frame_id is \"cpu\"")
      std_msgs::msg::Header header;

      @verbatim (language="comment", text=
        "number of online CPU cores")
      uint16 core_count;

      @verbatim (language="comment", text=
        "load of each online core, from 0.0 to 100.0 percent; empty if the number of cores just changed")
      sequence<float> core_load;

      @verbatim (language="comment", text=
        "CPU temperature, in degrees Celsius; NaN if it can't be read")
      double temperature;

      @verbatim (language="comment", text=
        "one of the LEVEL_* constants")
      @default (value=0)
      uint8 level;

      @verbatim (language="comment", text=
        "short description of the level, for humans")
      string<64> message;
    };
  };
};
```

The translation shows the meaning of the ROS types: `float32` and `float64` are the `float` and `double` of IDL, an unbounded array is a `sequence`, a bounded array is a `sequence<T, N>`, a bounded string is a `string<N>`, default values become `@default` annotations, the comments become `@verbatim` annotations, and the constants move to a separate module. A service becomes two structures, `SetCpuLimits_Request` and `SetCpuLimits_Response`, and an action becomes several structures and services. You can also write `.idl` files by hand and list them in `rosidl_generate_interfaces()`: they give access to a few features that the `.msg` format lacks, but `.msg` files are simpler, and they are what everybody reads.

### 2. Parsing

The `rosidl_parser` package reads the `.idl` files into an abstract description of the types: their fields, types, bounds, defaults and constants. All the generators of the next stage work on this description, so none of them has to parse files on its own.

### 3. The generators: C, C++ and Python code

Each generator is a separate package that registers itself with rosidl. The `rosidl_default_generators` package that we added to `package.xml` is a group that brings in the standard ones, and each of them produces code from templates:

- **`rosidl_generator_c`** generates C structures and the functions to initialize, copy and destroy them. `rcl`, the C library under both `rclcpp` and `rclpy`, works with these.
- **`rosidl_generator_cpp`** generates the C++ code, which is header-only. `my_interfaces/msg/cpu_status.hpp` just includes the files of the `detail` folder. `cpu_status__struct.hpp` holds the structure: a template `CpuStatus_<Allocator>`, with the constants as `static constexpr` members, and the alias `CpuStatus` that you use. `cpu_status__builder.hpp` lets you build a message field by field, in one expression. `cpu_status__traits.hpp` has functions like `to_yaml()`, which prints a message the way `ros2 topic echo` does. `cpu_status__type_support.hpp` connects the type to the type supports described below.
- **`rosidl_generator_py`** generates the Python class, in `_cpu_status.py`, and a small **C extension** that converts a Python message to the C structure and back. Python messages don't travel as Python objects: when you publish, `rclpy` converts the message to its C structure, field by field, and `rcl` publishes that. This conversion is part of the reason why large messages, like images and point clouds, are much slower in Python than in C++.
- **`rosidl_generator_type_description`** (Iron and newer) generates a JSON description of each type, and a **type hash** computed from it, a string that starts with `RIHS01_`. Two definitions with the same name but different fields, in name, type, array size or bound, have different hashes; comments, constants and default values aren't part of the hash.

The generated files end up in the `install` folder: the C++ headers under `install/my_interfaces/include/my_interfaces/my_interfaces/`, the Python modules under `install/my_interfaces/lib/python3.X/site-packages/my_interfaces/`, and the original `.msg`, the `.idl` and the JSON description under `install/my_interfaces/share/my_interfaces/`. Opening `cpu_status__struct.hpp` or `_cpu_status.py` once is the best way to understand what your definition turns into.

### 4. The type supports: from the code to bytes

A structure in memory isn't something that you can send on a network: it must be **serialized** into a sequence of bytes, and the subscriber must deserialize it. This is the job of the **type support** libraries, which are also generated for each interface, in two families:

- **Static type supports**, like `rosidl_typesupport_fastrtps_cpp` and `rosidl_typesupport_fastrtps_c`, generate dedicated code that writes each field of the structure in **CDR** (Common Data Representation), the binary format of DDS. They are fast, because the code knows the layout of the type at compile time.
- **Introspection type supports**, `rosidl_typesupport_introspection_cpp` and `rosidl_typesupport_introspection_c`, generate a table that describes the type: the name, offset and type of every field. A middleware can use it to serialize any type with generic code, and tools can use it to read messages of types that they don't know at compile time.

Above them, `rosidl_typesupport_cpp` and `rosidl_typesupport_c` are thin dispatchers: when a node creates a publisher, the dispatcher looks for the type support that the active middleware wants, loading the matching library at run time if there is more than one. That's why the same binary works when you switch `RMW_IMPLEMENTATION`, as explained in [ROS 2 Middleware Explained: DDS, Zenoh and RMW](/tutorials/ros2/understanding-ros2-middleware/).

### Putting it together: what happens when you publish

When the C++ node calls `_publisher->publish(msg)`:

1. `rclcpp` passes the `CpuStatus` structure, with the handle of its C++ type support, down to `rcl` and to the RMW layer.
2. The RMW implementation serializes the structure into CDR, using the type support, and hands the bytes to the middleware. In DDS, the topic type is called `my_interfaces::msg::dds_::CpuStatus_`.
3. On the other side, the middleware delivers the bytes to the Python node, where the C type support deserializes them into a C structure, and the C extension generated by `rosidl_generator_py` converts it into a `CpuStatus` Python object, which is passed to the callback.

This is also why both sides must be built from the same definition: the bytes on the wire carry the values, not the names or the types of the fields. If the publisher writes a `uint16` where the subscriber expects a `float32`, the subscriber reads garbage, or, as we'll see, receives nothing at all.

Since Iron, nodes also announce the type hash of each topic during discovery, and `ros2 topic info -v` shows it. With Fast DDS, a different hash produces no warning, but what happens depends on the distribution. To try it, I changed `core_count` to `uint32` in a copy of the workspace and ran the Python monitor from that copy, with the C++ publisher of the original workspace:

- On **Jazzy**, the two nodes match, and the subscriber reads the bytes with its own layout. The monitor kept running without any warning, and the values even looked right, by luck of the alignment of the fields.
- On **Lyrical**, the monitor received no message at all, still without any warning on either side.

Either way, no log tells you what's wrong. Only the hashes, the same on both distributions, show that the definitions differ:

```text
$ ros2 topic info -v /cpu_status
Type: my_interfaces/msg/CpuStatus

Publisher count: 1

Node name: cpu_status_publisher
Node namespace: /
Topic type: my_interfaces/msg/CpuStatus
Topic type hash: RIHS01_c233daa70ab2a2f49f308fcd31f875fb1aa2e36b13a15efc63b3eda289448403
Endpoint type: PUBLISHER
...

Subscription count: 1

Node name: cpu_status_monitor
Node namespace: /
Topic type: my_interfaces/msg/CpuStatus
Topic type hash: RIHS01_1933c5c17f362436e43bff95f976956c872ecbf88bb505435397b9b5bb8d7393
Endpoint type: SUBSCRIPTION
...
```

## Troubleshooting

**"The passed message type is invalid", "Unknown package 'my_interfaces'" or "No module named 'my_interfaces'"**, from `ros2 topic echo`, `ros2 service call`, `ros2 interface show` or a Python node. The terminal doesn't know the type: source the workspace with `source ~/ros2_ws/install/setup.bash`, in every terminal. If you just added the type, build `my_interfaces` again.

**`fatal error: my_interfaces/msg/cpu_status.hpp: No such file or directory`**, when building a C++ package. Check the name of the include: the file name is the type name in *snake_case*: `CpuStatus` becomes `cpu_status.hpp`. Then check that the package has `find_package(my_interfaces REQUIRED)` and links `${my_interfaces_TARGETS}` in `CMakeLists.txt`, and `<depend>my_interfaces</depend>` in `package.xml`.

**Errors from `rosidl_generate_interfaces()` when building the interface package.** The message usually names the file and the line. The most common causes are a field name with uppercase letters or double underscores, a file name that isn't *CamelCase*, a default value for a nested type, and a nested type whose package is missing from `DEPENDENCIES`.

**You changed a definition, but the nodes still see the old one.** Interfaces are compiled: after changing a `.msg`, `.srv` or `.action` file, build `my_interfaces` again, and then **every C++ package that uses it**, because the C++ code of those packages was compiled with the old headers. Python packages import the new code at run time. The simplest way is to build the whole workspace. In a running system, restart every node that uses the type, C++ and Python.

**Two nodes use the same type, but the data is wrong, or they don't communicate.** Both must use code generated from the same definition. If one computer, or a Docker container, has an older version of `my_interfaces`, the two definitions have the same name but different content: see [what happens when you publish](#putting-it-together-what-happens-when-you-publish). Compare the `Topic type hash` lines of `ros2 topic info -v /cpu_status`: different hashes mean different definitions. Build the same version of the interface package everywhere, with the same ROS 2 distribution, as explained in [ROS 2 on Multiple Machines](/tutorials/ros2/ros2-multi-machine-networking/#the-same-distribution-on-every-machine).

**`AssertionError` in Python when assigning a field.** You enabled the checks with `ROS_PYTHON_CHECK_FIELDS=1`, and the value doesn't fit the type of the field: a negative number in an unsigned field, a number out of range, a string longer than its bound, a list of the wrong length for a fixed-size array, or a value of the wrong type, like an `int` for a `string`. The error message says which field failed and what it accepts. Without the checks, the same mistakes pass silently and give wrong data, or fail only when the node publishes: with the default build type of colcon, a `float` in an integer field even stops the Python process with a failed C assertion. In C++, out-of-range numbers compile, and give wrong data at run time.

## Conclusion

An interface is a contract between nodes, written in a `.msg`, `.srv` or `.action` file, and turned into C++ and Python code by the build. Before writing one, look for a standard type, with `ros2 interface list` and `ros2 interface show`. When you write your own, choose the smallest built-in type that holds every value, use unbounded arrays unless the size is fixed or must be bounded, give default values to the fields of service requests, name the values of a field with constants, and write the unit of every field in its comment. Add a `std_msgs/Header` to every message that carries a measurement, stamp it with the time of the measurement, taken from the node clock, and set the `frame_id` of the sensor. Keep the interfaces in a dedicated package, declare every package that they use as a dependency, and rebuild everything that uses them when they change.

## Test your knowledge

**1. A field stores the battery charge, as a percentage from 0 to 100 without decimals. Which type is the best fit?**

- a) `uint8`
- b) `int64`
- c) `char`
- d) `string`

<details>
<summary>Show correct answer</summary>
<br>
<strong>a) <code>uint8</code></strong><br>
It holds every value from 0 to 255, so 0 to 100 fits, and it says that the value is never negative. <code>int64</code> works, but uses 8 bytes for a value that needs one. <code>char</code> is also an 8-bit value in C++, but its name suggests a character, and it's a leftover from ROS 1. A number in a <code>string</code> must be converted by every node that reads it.
</details>

---

**2. Which statements about `std_msgs/Header` are correct? (select all that apply)**

- a) `stamp` should be the time when the data was measured
- b) `stamp` should be set right before calling `publish()`, so that it's as recent as possible
- c) `frame_id` is the name of the coordinate frame where the data was measured
- d) It has a `seq` field that counts the messages, as in ROS 1
- e) The time should come from the clock of the node, so that it follows the simulation time

<details>
<summary>Show correct answers</summary>
<br>
<strong>a, c, e</strong><br>
The stamp is the time of the measurement, even if the message is published later (b is wrong): that's what lets other nodes match data from different sensors, and transform the data at the right time. The <code>seq</code> field was removed in ROS 2 (d is wrong).
</details>

---

**3. In a `.srv` file of the `my_interfaces` package, how do you declare a field of type `my_interfaces/msg/CpuStatus`?**

- a) `my_interfaces/msg/CpuStatus status`
- b) `my_interfaces/CpuStatus status`
- c) `CpuStatus status`
- d) `msg/CpuStatus status`

<details>
<summary>Show correct answer</summary>
<br>
<strong>c) <code>CpuStatus status</code></strong><br>
A type of the same package is written without the package name. A type of another package is written as <code>package/TypeName</code>, without the <code>msg</code> part, like <code>std_msgs/Header</code>. The full name with <code>msg</code> is used on the command line and in code, not in interface files.
</details>

---

**4. Which line is a valid constant definition?**

- a) `uint8 LEVEL_WARN 1`
- b) `uint8 LEVEL_WARN=1`
- c) `uint8 level_warn=1`
- d) `const uint8 LEVEL_WARN=1`

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) <code>uint8 LEVEL_WARN=1</code></strong><br>
A constant uses an <code>=</code> sign and an UPPERCASE name. Line a is a field named <code>LEVEL_WARN</code> with a default value of 1, which fails because field names must be lowercase. Line c has a lowercase name, which isn't allowed for constants. There is no <code>const</code> keyword.
</details>

---

**5. A message has the field `float64[9] covariance`. What is its type in C++ and in Python?**

- a) `std::vector<double>` and `list`
- b) `std::array<double, 9>` and `numpy.ndarray`
- c) `rosidl_runtime_cpp::BoundedVector<double, 9>` and `array.array`
- d) `double *` and `tuple`

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) <code>std::array&lt;double, 9&gt;</code> and <code>numpy.ndarray</code></strong><br>
A fixed-size array always has exactly 9 elements. Unbounded arrays, <code>float64[]</code>, become a <code>std::vector</code> and an <code>array.array</code>; bounded arrays, <code>float64[&lt;=9]</code>, a <code>BoundedVector</code> and an <code>array.array</code>.
</details>

---

**6. You added a field to `CpuStatus.msg` and built only `my_interfaces`. The C++ publisher, which you didn't rebuild, still runs. What should you do?**

- a) Nothing: the new field is added automatically when the node publishes
- b) Rebuild every package that uses `my_interfaces`, then restart their nodes
- c) Rebuild only the Python packages, because C++ reads the definition at run time
- d) Delete the `install` folder of `my_interfaces`

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) Rebuild every package that uses <code>my_interfaces</code>, then restart their nodes</strong><br>
The C++ node was compiled with the old generated headers, so it still uses the old definition, which no longer matches that of the nodes that load the new one. Every C++ package that uses the interface must be rebuilt, and every running node restarted; Python nodes only need the restart.
</details>

---

## What's next

Your nodes can now exchange data with types that say exactly what the data is. Our `CpuStatus` message has its own OK, WARN and ERROR levels, but ROS 2 already has a standard way for every node to report its health: the next tutorial, [ROS 2 Diagnostics: Monitor the Health of Your Robot](/tutorials/ros2/ros2-diagnostics/), adds it to the `cpu_status_publisher` node and shows the whole robot in one window.

**Happy robotics programming!** :robot:
