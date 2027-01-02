---
title: "ROS 2 Diagnostics: Monitor the Health of Your Robot"
last_modified_at: 2026-12-19 00:38:59 +01:00
date: 2026-12-18 21:00:00 +01:00
short_title: "ROS 2 Diagnostics"
description: "Monitor robot health with ROS 2 diagnostics in C++ and Python: diagnostic_updater, topic rate checks, diagnostic_aggregator, rqt_robot_monitor and Foxglove."
excerpt: "Report the health of your robot on /diagnostics with diagnostic_updater in C++ and Python, group it with the aggregator, and see it in rqt_robot_monitor."
author: "Walter Lucetti"
index: 1088
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/ros2/ros2-diagnostics.jpg
  overlay_flip: true
  teaser: /assets/images/ros2/ros2-diagnostics.jpg
  og_image_alt: "ROS 2 logo above the title ROS 2 Diagnostics: Monitor the Health of Your Robot in glowing amber, with OK, WARN, ERROR, STALE icons and a status tree"
  actions:
    - label: "<i class='fas fa-globe'></i> Official ROS 2 Website"
      url: "https://www.ros.org/"
      target: _blank
    - label: "<i class='fab fa-github'></i> ROS diagnostics on GitHub"
      url: "https://github.com/ros/diagnostics"
      target: _blank
layout: single
classes: single
categories:
  - "Tutorials"
tags:
  - "ROS 2"
  - "Mobile Robots"
  - "Diagnostics"
---

## Introduction

A robot is a collection of devices and programs that fail in many small ways: a USB camera that drops frames, a lidar that stops sending scans, a CPU that throttles because it's too hot, a disk that fills up while recording a bag. When something goes wrong in the field, the first question is always the same: **which part is not working?** Reading the logs of twenty nodes to find out is slow, and the answer often comes too late.

ROS 2 has a standard answer to this question: **diagnostics**. Every node that drives a device, or does important work, reports its health on a single topic, `/diagnostics`, with a simple status (OK, WARN or ERROR), a short message, and a list of values. An aggregator node collects all the reports, groups them by subsystem, and computes the health of the whole robot. A GUI, `rqt_robot_monitor`, shows it all in a tree, with green, yellow and red icons.

Many drivers already publish diagnostics: the [ZED ROS 2 Wrapper](https://github.com/stereolabs/zed-ros2-wrapper) that I maintain at [StereoLabs](https://www.stereolabs.com/), for example, publishes diagnostics with the frame rate, the processing time, the temperature of the camera, and other useful details to check the status of the device and the node.

In [ROS 2 Custom Messages, Services and Actions](/tutorials/ros2/ros2-custom-interfaces/) we wrote a `CpuStatus` message with OK, WARN and ERROR levels, and I noted that it overlaps with the standard diagnostics. In this tutorial we connect the two: we add standard diagnostics to the C++ node of that tutorial, write a small diagnostic node in Python, group everything with the aggregator, and watch the result in `rqt_robot_monitor`.

By the end of this tutorial you will be able to:

- Explain the diagnostics system of ROS 2: the messages, the `/diagnostics` topic, the levels and the tools.
- Add diagnostic tasks to a node with `diagnostic_updater`, in C++ and in Python.
- Monitor the frequency and the timestamps of a topic with `TopicDiagnostic`.
- Configure the `diagnostic_aggregator` to group the diagnostics of a robot by subsystem.
- Watch the diagnostics with `rqt_robot_monitor` and `ros2 topic echo`, and understand **STALE** items.
- Reuse the ready-made monitors of `diagnostic_common_diagnostics` for CPU, memory and disks.

## Prerequisites

1. **ROS 2 installed**: follow my [Install ROS 2 on Ubuntu: Jazzy, Lyrical and Humble](/tutorials/ros2/installing-ros2/) tutorial if needed. The code of this tutorial targets **Jazzy** and **Lyrical**.
2. **The workspace of the previous tutorials**, with the `my_cpp_pkg`, `my_py_pkg` and `my_interfaces` packages, and the `cpu_status_publisher` node of [ROS 2 Custom Messages, Services and Actions](/tutorials/ros2/ros2-custom-interfaces/).
3. **The diagnostics packages and the monitor GUI**, which aren't part of every ROS 2 installation:

   ```bash
   sudo apt install ros-${ROS_DISTRO}-diagnostics ros-${ROS_DISTRO}-rqt-robot-monitor ros-${ROS_DISTRO}-rqt-runtime-monitor
   ```

   `ros-${ROS_DISTRO}-diagnostics` installs all the packages of the [ROS diagnostics repository](https://github.com/ros/diagnostics): `diagnostic_updater`, `diagnostic_aggregator`, `diagnostic_common_diagnostics`, `diagnostic_remote_logging` and `self_test`. The messages, `diagnostic_msgs`, are part of every ROS 2 installation.

## How ROS 2 diagnostics work

{% include figure popup=true image_path="/assets/images/tutorials/ros2_diagnostics/diagnostics-data-flow.svg" alt="Data flow of ROS 2 diagnostics: cpu_status_publisher, disk_monitor and device drivers publish on /diagnostics; the aggregator_node groups the statuses into a Robot tree and publishes /diagnostics_agg, read by rqt_robot_monitor, and /diagnostics_toplevel_state, read by a supervisor node; rqt_runtime_monitor and Foxglove read /diagnostics directly" caption="The nodes report on /diagnostics, the aggregator groups the reports into a tree, and the tools show the result. In the second round of the animation, disk_monitor stops: the aggregator marks its item STALE, and the robot turns to ERROR." %}

The system has three layers:

1. **Nodes report their health.** Each node that has something to report publishes a `diagnostic_msgs/msg/DiagnosticArray` message on the `/diagnostics` topic, usually once per second. Device drivers do it for their hardware; other nodes can do it for their own processing, like the rate of a perception pipeline. The `diagnostic_updater` library, in C++ and Python, does most of the work.
2. **The aggregator collects and groups.** The `aggregator_node` of `diagnostic_aggregator` subscribes to `/diagnostics` and sorts the reports into a tree of subsystems, like `Robot/Sensors/Front camera`. It computes the level of every group from the levels of its items, and publishes the tree on `/diagnostics_agg`. It also publishes the level of the whole robot on `/diagnostics_toplevel_state`.
3. **Tools show the result.** `rqt_robot_monitor` shows the aggregated tree; `rqt_runtime_monitor` shows the raw `/diagnostics` messages; Foxglove has two diagnostics panels; and `ros2 topic echo` works on both topics. A supervisor node can subscribe to `/diagnostics_toplevel_state` and, for example, stop the motors on an ERROR or a STALE.

### The messages

`ros2 interface show` prints the three types of `diagnostic_msgs`:

```text
$ ros2 interface show diagnostic_msgs/msg/DiagnosticArray
# This message is used to send diagnostic information about the state of the robot.
std_msgs/Header header # for timestamp
DiagnosticStatus[] status # an array of components being reported on
```

```text
$ ros2 interface show diagnostic_msgs/msg/DiagnosticStatus
# This message holds the status of an individual component of the robot.

# Possible levels of operations.
byte OK=0
byte WARN=1
byte ERROR=2
byte STALE=3

# Level of operation enumerated above.
byte level
# A description of the test/component reporting.
string name
# A description of the status.
string message
# A hardware unique string.
string hardware_id
# An array of values associated with the status.
KeyValue[] values
```

```text
$ ros2 interface show diagnostic_msgs/msg/KeyValue
# What to label this value when viewing.
string key
# A value to track over time.
string value
```

After the custom interfaces tutorial, you can read these definitions at a glance: an array of statuses with a header, constants used as an enumeration for the level, and a list of key and value pairs. A few details matter:

- **`name`** identifies the component, like `cpu_status_publisher: CPU temperature`. The aggregator sorts the statuses by name, so names must be stable and unique.
- **`message`** is a short summary for humans: `OK`, `Frame rate too low`, `Disk almost full`. The details go in the values.
- **`hardware_id`** identifies the physical device: the serial number of a camera, the port of a motor controller, the name of a computer. It tells you which unit to replace when two identical devices are on the robot.
- **`values`** are strings, even for numbers: the key is the label, the value is the text to show, units included. They are meant for humans and for logs, not for control loops: a node that needs the temperature to make a decision should subscribe to a typed topic, like our `cpu_status`.
- **`level`** is a `byte`. As we saw in the custom interfaces tutorial, a `byte` is a `uint8_t` in C++ but a `bytes` object of length 1 in Python. In Python, always set and compare the level with the constants, like `DiagnosticStatus.WARN`, never with a number: a plain `int` crashes the node when the status is published.

### The levels

| Level   | Value | Meaning                                                         | Who sets it                  |
| ------- | ----- | --------------------------------------------------------------- | ---------------------------- |
| `OK`    | 0     | The component works as expected                                 | The node                     |
| `WARN`  | 1     | It works, but something needs attention: hot, slow, almost full | The node                     |
| `ERROR` | 2     | It doesn't work, or its data can't be trusted                   | The node                     |
| `STALE` | 3     | No news: the component stopped reporting                        | The aggregator and the tools |

`STALE` is different from the other three: a node shouldn't set it for itself. The aggregator marks an item as STALE when it receives no update within a timeout, 5 seconds by default. That's how a crashed node, or a frozen driver, becomes visible: it can't report its own failure, but its silence is reported for it.

## Adding diagnostics to a C++ node

`diagnostic_updater` gives a node an `Updater` object, which publishes on `/diagnostics` at a fixed period. You register **tasks** with it: functions that fill a status. At every period the updater calls each task, collects the statuses in a `DiagnosticArray` and publishes it.

We add three tasks to the `cpu_status_publisher` of the custom interfaces tutorial:

- **CPU temperature**: OK, WARN or ERROR, with the same thresholds that the node already uses for its `CpuStatus` messages.
- **CPU load**: WARN when the average load of the cores stays above a threshold, with the load of each core as values.
- **cpu_status topic status**: a ready-made task that checks that the node really publishes `cpu_status` at 1 Hz, and that the timestamps of the messages are recent.

### The updated node

Open `~/ros2_ws/src/my_cpp_pkg/src/cpu_status_publisher.cpp`. The helper functions at the top of the file, from `read_word()` to `read_core_times()`, don't change. Add the new include files to the list at the top:

```cpp
#include <numeric>
#include <unistd.h>

#include "diagnostic_msgs/msg/diagnostic_status.hpp"
#include "diagnostic_updater/diagnostic_updater.hpp"
#include "diagnostic_updater/publisher.hpp"
```

Then replace the `CpuStatusPublisher` class with this version. The lines that are new for diagnostics are marked with a `// Diagnostics` comment:

```cpp
using diagnostic_msgs::msg::DiagnosticStatus;
using diagnostic_updater::DiagnosticStatusWrapper;

class CpuStatusPublisher : public rclcpp::Node
{
public:
  CpuStatusPublisher()
  : Node("cpu_status_publisher"),
    // Diagnostics: the updater publishes on /diagnostics every 2 seconds
    _updater(this, 2.0),
    // Diagnostics: checks the frequency and the timestamps of the cpu_status topic
    _topic_diagnostic(
      "cpu_status", _updater,
      diagnostic_updater::FrequencyStatusParam(&_min_frequency, &_max_frequency, 0.1, 10),
      diagnostic_updater::TimeStampStatusParam(-1.0, 0.5),
      get_clock())
  {
    _temperature_file = find_cpu_temperature_file();
    if (_temperature_file.empty()) {
      RCLCPP_WARN(get_logger(), "No CPU temperature sensor found");
    }
    _previous_times = read_core_times();

    // Diagnostics: the hardware is this computer, identified by its host name
    char host_name[256] = {};
    gethostname(host_name, sizeof(host_name) - 1);
    _updater.setHardwareID(host_name);
    _updater.add("CPU temperature", this, &CpuStatusPublisher::check_temperature);
    _updater.add("CPU load", this, &CpuStatusPublisher::check_load);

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
    _topic_diagnostic.tick(rclcpp::Time(msg.header.stamp));  // Diagnostics
    _last_status = msg;
  }

  // Diagnostics: the status of the CPU temperature, from the last measurement
  void check_temperature(DiagnosticStatusWrapper & stat)
  {
    switch (_last_status.level) {
      case CpuStatus::LEVEL_OK:
        stat.summary(DiagnosticStatus::OK, _last_status.message);
        break;
      case CpuStatus::LEVEL_WARN:
        stat.summary(DiagnosticStatus::WARN, _last_status.message);
        break;
      default:
        stat.summary(DiagnosticStatus::ERROR, _last_status.message);
        break;
    }
    stat.addf("Temperature", "%.1f °C", _last_status.temperature);
    stat.addf("Warning threshold", "%.1f °C", _warn_temperature);
    stat.addf("Error threshold", "%.1f °C", _error_temperature);
    stat.add("Sensor", _temperature_file.string());
  }

  // Diagnostics: the status of the CPU load, from the last measurement
  void check_load(DiagnosticStatusWrapper & stat)
  {
    const auto & loads = _last_status.core_load;
    if (loads.empty()) {
      stat.summary(DiagnosticStatus::OK, "Waiting for the first load measurement");
      return;
    }

    const double average = std::accumulate(loads.begin(), loads.end(), 0.0) / loads.size();
    if (average >= _load_warn_percent) {
      stat.summary(DiagnosticStatus::WARN, "CPU busy");
    } else {
      stat.summary(DiagnosticStatus::OK, "OK");
    }
    stat.addf("Average load", "%.0f %%", average);
    for (size_t i = 0; i < loads.size(); ++i) {
      stat.addf("Core " + std::to_string(i), "%.0f %%", loads[i]);
    }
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

  // Diagnostics: these members must be declared in this order, see below
  double _load_warn_percent = 90.0;
  double _min_frequency = 1.0;
  double _max_frequency = 1.0;
  diagnostic_updater::Updater _updater;
  diagnostic_updater::TopicDiagnostic _topic_diagnostic;

  rclcpp::Publisher<CpuStatus>::SharedPtr _publisher;
  rclcpp::Service<SetCpuLimits>::SharedPtr _service;
  rclcpp::TimerBase::SharedPtr _timer;
};
```

Let's look at the new parts.

- **`_updater(this, 2.0)`** creates the updater for this node. It creates the publisher of `/diagnostics` and a timer that calls the tasks every 2 seconds, for the reason explained below. It also declares two parameters of the node: `diagnostic_updater.period`, which overrides the period of the constructor, and `diagnostic_updater.use_fqn`, which adds the namespace to the names of the statuses. You can set them from the command line or from a YAML file, as explained in [ROS 2 Parameters: YAML Files and Dynamic Reconfigure](/tutorials/ros2/configure-node-with-parameters/), but only at startup: the updater reads them once, when it's created, so changing them at run time has no effect.
- **`setHardwareID()`** sets the `hardware_id` of every status of the updater. Here the hardware is the computer itself, so the host name identifies it. If you don't set it, the updater logs a warning, once, the first time all its statuses are OK. For software with no hardware, set it to `none`.
- **`_updater.add("CPU temperature", this, &CpuStatusPublisher::check_temperature)`** registers a task: a name and a method that receives a `DiagnosticStatusWrapper`. The same `add()` also accepts a free function or a lambda.
- **The tasks** fill the status with two calls. `summary(level, message)` sets the level and the message; `add(key, value)` and `addf(key, format, ...)` append a key and value pair, with `printf` formatting. Before calling a task, the updater sets the level to ERROR and the message to `No message was set`: a task that forgets to call `summary()` reports an error, which is the safe choice.
- **The tasks read the last measurement**, `_last_status`, instead of measuring again. A diagnostic task should be fast: all the tasks of an updater run in the same timer callback, in the [executor](/tutorials/ros2/ros2-executors-callback-groups/) of the node, so a slow task delays everything else. In particular, never call a service, or wait for anything, inside a task.
- **The temperature task translates our levels** into diagnostic levels with a `switch`. The values happen to be the same, 0, 1 and 2, but writing the translation makes the code independent of that coincidence.
- **`TopicDiagnostic`** is a ready-made task that combines two checks:
  - **`FrequencyStatusParam(&_min_frequency, &_max_frequency, 0.1, 10)`**: the rate of the topic must stay between the minimum and the maximum frequency, with a tolerance of 10% (0.1), measured over a window of the last 10 updates. Here both are 1 Hz, so anything between 0.9 and 1.1 Hz is OK. Outside that range, the check reports WARN; when no message at all falls in the window, here the last 20 seconds, it reports ERROR. A topic that just stopped is first reported as a warning. The frequencies are passed as pointers, so that the node can change them at run time.
  - **`TimeStampStatusParam(-1.0, 0.5)`**: the timestamp passed to `tick()` must be at most 1 s in the future and at most 0.5 s in the past. A node that publishes old data, or a computer whose clock jumped, gets an ERROR.
- **`_topic_diagnostic.tick(...)`** is called right after each `publish()`, with the timestamp of the message. The task registers itself with the updater in its constructor, with the name `cpu_status topic status`.
- **We pass `get_clock()` to `TopicDiagnostic`**: without it, both checks use the system clock. In simulation that's wrong: the timestamps follow the simulation time, not the system time.
- **The order of the members matters.** C++ initializes members in the order in which they are declared, not in the order of the initializer list. `_topic_diagnostic` registers itself with `_updater` in its constructor, so `_updater` must be declared before it; keep the two frequencies before it too, since it keeps pointers to them. GCC and Clang warn with `-Wall` (`-Wreorder`) when the initializer list doesn't follow the order of the declarations.

**Why a period of 2 seconds**, instead of the default of 1 second? The frequency check counts the messages over the last 10 updates. With an updater at 1 Hz, the window lasts 10 seconds, and a topic at 1 Hz puts 9, 10 or 11 messages in it, depending on how the two timers line up. 9 messages in slightly more than 10 seconds is just below 0.9 Hz, so the status flickers to `Frequency too low.` for no real reason: in my tests on Jazzy, it happened once in 40 seconds. With a period of 2 seconds, the window lasts 20 seconds, and one message more or less changes the measured rate by only 5%. The timestamp check has a similar problem: it reports a warning, `No data since last update.`, when `tick()` hasn't been called at all since the previous update. As a rule, the period of the updater must be longer than the period of the slowest topic that it checks, and the window, the window size times the period, must hold enough messages that one more or one less stays well within the tolerance: with 10%, aim for 20 messages or more. For topics at 10 Hz or more, the default of 1 second is fine.

> :bulb: **TIP**: for a publisher whose rate you want to monitor, `diagnostic_updater::DiagnosedPublisher` wraps an `rclcpp` publisher and a `TopicDiagnostic` together: its `publish()` sends the message and calls `tick()` with the timestamp of the message header. Its status is named after the full topic name, like `/cpu_status topic status`. It needs a message with a header; for messages without one, use `HeaderlessTopicDiagnostic`, which checks only the frequency.

### Building and running

Add the dependencies to `~/ros2_ws/src/my_cpp_pkg/package.xml`, after the existing ones:

```xml
  <depend>diagnostic_updater</depend>
  <depend>diagnostic_msgs</depend>
```

In `~/ros2_ws/src/my_cpp_pkg/CMakeLists.txt`, find the two packages, and add their targets to the link line of `cpu_status_publisher`:

```cmake
find_package(diagnostic_updater REQUIRED)
find_package(diagnostic_msgs REQUIRED)

add_executable(cpu_status_publisher src/cpu_status_publisher.cpp)
target_link_libraries(cpu_status_publisher
  ${rclcpp_TARGETS} ${my_interfaces_TARGETS} ${diagnostic_updater_TARGETS} ${diagnostic_msgs_TARGETS})
```

Build, and run the node:

```bash
cd ~/ros2_ws
colcon build --symlink-install --packages-select my_cpp_pkg
source install/setup.bash
ros2 run my_cpp_pkg cpu_status_publisher
```

In a second terminal, look at the raw diagnostics:

```bash
source ~/ros2_ws/install/setup.bash
ros2 topic echo /diagnostics
```

```text
header:
  stamp:
    sec: 1797626603
    nanosec: 160818751
  frame_id: ''
status:
- level: "\0"
  name: 'cpu_status_publisher: cpu_status topic status'
  message: ''
  hardware_id: robot-pc
  values:
  - key: Events in window
    value: '20'
  - key: Events since startup
    value: '23'
  - key: Duration of window (s)
    value: '20.000040'
  - key: Actual frequency (Hz)
    value: '0.999998'
  - key: Target frequency (Hz)
    value: '1.000000'
  - key: Minimum acceptable frequency (Hz)
    value: '0.900000'
  - key: Maximum acceptable frequency (Hz)
    value: '1.100000'
  - key: 'Earliest timestamp delay:'
    value: '0.000363'
  - key: 'Latest timestamp delay:'
    value: '0.000364'
  - key: 'Earliest acceptable timestamp delay:'
    value: '-1.000000'
  - key: 'Latest acceptable timestamp delay:'
    value: '0.500000'
  - key: 'Late diagnostic update count:'
    value: '0'
  - key: 'Early diagnostic update count:'
    value: '0'
  - key: 'Zero seen diagnostic update count:'
    value: '0'
- level: "\0"
  name: 'cpu_status_publisher: CPU temperature'
  message: OK
  hardware_id: robot-pc
  values:
  - key: Temperature
    value: 45.5 °C
  - key: Warning threshold
    value: 70.0 °C
  - key: Error threshold
    value: 85.0 °C
  - key: Sensor
    value: /sys/class/hwmon/hwmon3/temp1_input
- level: "\0"
  name: 'cpu_status_publisher: CPU load'
  message: OK
  hardware_id: robot-pc
  values:
  - key: Average load
    value: 13 %
  - key: Core 0
    value: 70 %
  - key: Core 1
    value: 10 %
  # ... one value for each core, up to Core 11
---
```

Every 2 seconds, the node publishes a `DiagnosticArray` with three statuses. Because `level` is a `byte` field, `ros2 topic echo` prints it as an escaped byte, not as a plain number: `"\0"` is OK, `"\x01"` is WARN, `"\x02"` is ERROR and `"\x03"` is STALE. The names of the statuses start with `cpu_status_publisher:`, the name of the node and a colon, which the updater adds before the name of each task. The `cpu_status topic status` merges the frequency and the timestamp checks into one status, with values like `Events in window`, `Actual frequency (Hz)` and `Latest timestamp delay:`. When both checks pass, its message is empty: the merged status only collects the messages of the checks that fail.

> :pushpin: **Note**: for about 10 seconds after the start, the `cpu_status topic status` reports the warning `Frequency too low.` The window of the frequency check starts when the node starts, but the first message comes one second later: after *t* seconds, the check has seen *t* - 1 messages, and the measured rate stays below 0.9 Hz until *t* reaches 10. Expect the same short warning from every node that checks its topics, each time it starts.

To see a warning, use the `set_cpu_limits` service of the custom interfaces tutorial to lower the warning threshold below the current temperature of your CPU:

```bash
ros2 service call /set_cpu_limits my_interfaces/srv/SetCpuLimits "{warn_temperature: 30.0}"
```

Within a few seconds, the level of `cpu_status_publisher: CPU temperature` becomes 1, `WARN`:

```text
- level: "\x01"
  name: 'cpu_status_publisher: CPU temperature'
  message: CPU hot
  hardware_id: robot-pc
  values:
  - key: Temperature
    value: 43.6 °C
  - key: Warning threshold
    value: 30.0 °C
  - key: Error threshold
    value: 85.0 °C
  - key: Sensor
    value: /sys/class/hwmon/hwmon3/temp1_input
```

## A diagnostic node in Python

Not every diagnostic belongs in an existing node. Sometimes you want to watch a resource that no node owns: the free space of the disk where the robot records its bags, the battery of the laptop that runs the operator interface, the connection to a remote server. A small node that does only diagnostics is the right tool. Let's write one in Python: a node that watches the free space of a disk.

Create the file `~/ros2_ws/src/my_py_pkg/my_py_pkg/disk_monitor.py`:

```python
import shutil
import socket

from diagnostic_msgs.msg import DiagnosticStatus
from diagnostic_updater import Updater
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class DiskMonitor(Node):

    def __init__(self):
        super().__init__('disk_monitor')
        self._path = self.declare_parameter('path', '/').value
        self._warn_free_percent = self.declare_parameter('warn_free_percent', 20.0).value
        self._error_free_percent = self.declare_parameter('error_free_percent', 5.0).value

        self._updater = Updater(self)
        self._updater.setHardwareID(socket.gethostname())
        self._updater.add('Disk space', self.check_disk_space)

    def check_disk_space(self, stat):
        try:
            usage = shutil.disk_usage(self._path)
        except OSError as error:
            stat.summary(DiagnosticStatus.ERROR, f'Cannot read {self._path}: {error.strerror}')
            return stat

        free_percent = 100.0 * usage.free / usage.total
        if free_percent < self._error_free_percent:
            stat.summary(DiagnosticStatus.ERROR, 'Disk almost full')
        elif free_percent < self._warn_free_percent:
            stat.summary(DiagnosticStatus.WARN, 'Low disk space')
        else:
            stat.summary(DiagnosticStatus.OK, 'OK')

        stat.add('Path', self._path)
        stat.add('Free space', f'{usage.free / 1e9:.1f} GB ({free_percent:.1f} %)')
        stat.add('Total size', f'{usage.total / 1e9:.1f} GB')
        return stat


def main(args=None):
    rclpy.init(args=args)
    node = DiskMonitor()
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

The Python API is almost the same as the C++ one, with a few differences:

- **`Updater(self)`** takes the node; `setHardwareID()` and `add(name, function)` work as in C++.
- **A Python task must return the status.** The updater uses the value returned by the task, not the object it passed in. A task that forgets `return stat` returns `None`, and the node crashes with an `AttributeError` at its first update. It's an easy mistake to make.
- **There is no `addf()`, and `add()` doesn't convert the value**: it must already be a string. A number crashes the node when the status is published, so format every value with an f-string, units included.
- **The path and the thresholds are parameters**, so you can watch another disk, like the one where you record bags, without changing the code: `--ros-args -p path:=/media/data`.

Declare the executable in the `entry_points` of `~/ros2_ws/src/my_py_pkg/setup.py`:

```python
    entry_points={
        'console_scripts': [
            'hello_node = my_py_pkg.hello_node:main',
            # ... the executables of the previous tutorials
            'disk_monitor = my_py_pkg.disk_monitor:main',
        ],
    },
```

Add the runtime dependencies to `~/ros2_ws/src/my_py_pkg/package.xml`:

```xml
  <exec_depend>diagnostic_updater</exec_depend>
  <exec_depend>diagnostic_msgs</exec_depend>
```

Build and run it:

```bash
cd ~/ros2_ws
colcon build --symlink-install --packages-select my_py_pkg
source install/setup.bash
ros2 run my_py_pkg disk_monitor
```

Its status, `disk_monitor: Disk space`, appears on `/diagnostics` next to the three statuses of the C++ node: each node publishes its own `DiagnosticArray`, and every subscriber receives the messages of all of them.

## Grouping diagnostics with diagnostic_aggregator

With two nodes, the raw `/diagnostics` topic is still readable. With the twenty or fifty nodes of a real robot, it isn't: messages from different nodes arrive at different times, and nothing tells you that the front camera and the rear camera are both "sensors". The aggregator solves this. Its configuration is a list of **analyzers**: each one takes the statuses whose names match a rule, and puts them under a path of the tree.

Create the folder and the file `~/ros2_ws/src/my_py_pkg/config/diagnostics.yaml`:

```yaml
analyzers:
  ros__parameters:
    path: Robot
    computer:
      type: diagnostic_aggregator/GenericAnalyzer
      path: Computer
      find_and_remove_prefix: [ 'cpu_status_publisher', 'disk_monitor' ]
      timeout: 5.0
```

- **`analyzers:`** is the name of the aggregator node: the parameters of a YAML file are grouped by node name, as in every parameter file.
- **`path: Robot`** is the root of the tree: every group goes under it.
- **`computer:`** is an analyzer, with a name of our choice. Its `type` is the plugin to use. `GenericAnalyzer`, the most common, matches statuses by name, and its `path` is the name of the group.
- **`find_and_remove_prefix`** matches the statuses whose name starts with one of the strings, and removes that prefix in the tree: `cpu_status_publisher: CPU temperature` is shown as `/Robot/Computer/CPU temperature`. The other matching rules are `startswith`, `contains` and `regex`, where the whole name must match the regular expression; `remove_prefix` only shortens the names, without matching anything. For an exact name, use a `regex` without special characters. The ROS 1 rules `name` and `expected` don't help in ROS 2: `name` doesn't exist, and `expected` adds a placeholder item that stays STALE with the message `Missing`, even when the status is published.
- **`timeout`** is the number of seconds without updates after which an item becomes STALE.

You can nest groups with the `diagnostic_aggregator/AnalyzerGroup` type, whose own `analyzers` parameter lists the analyzers inside it: for example, a `Sensors` group with a `Cameras` and a `Lidars` group inside. Every status that no analyzer matches goes to a group called `Other`. Make sure that every node you care about is matched: a status in `Other` that stops arriving is removed after 5 seconds, not marked STALE.

Start the aggregator with the configuration, in a third terminal:

```bash
ros2 run diagnostic_aggregator aggregator_node \
  --ros-args --params-file ~/ros2_ws/src/my_py_pkg/config/diagnostics.yaml
```

> :pushpin: **Note**: here the configuration file stays in the source folder, to keep the example short. In a real package, install it with the package and start the aggregator from a launch file, as shown in [ROS 2 Python Launch Files and Launch Arguments](/tutorials/ros2/python-launch-explained/): the whole diagnostics setup of a robot then starts with one command.

### Watching the diagnostics in rqt_robot_monitor

Start the monitor GUI, in a fourth terminal:

```bash
ros2 run rqt_robot_monitor rqt_robot_monitor
```

{% include figure popup=true image_path="/assets/images/tutorials/ros2_diagnostics/rqt_robot_monitor_warning.jpg" alt="rqt_robot_monitor showing the tree Robot, Computer with CPU load, CPU temperature, cpu_status topic status and Disk space; CPU temperature is a warning with the message CPU hot, and it is also listed in the Warned Device panel" caption="rqt_robot_monitor, after lowering the warning threshold of the CPU temperature: the warning goes up to Computer and to Robot." %}

`rqt_robot_monitor` subscribes to `/diagnostics_agg` and shows the tree: `Robot`, then `Computer`, then the four items, with the names that the analyzer has shortened. Each group has the level of its worst item, so a single warning anywhere is visible from the root. The tree expands one level at a time; select `Robot` and press `*` to expand it all. Double-click an item to see its message, its hardware ID and all its values. The top of the window shows the separate lists of the items with errors and with warnings.

From the command line, the aggregated topics work like any other topic:

```bash
ros2 topic echo /diagnostics_agg
ros2 topic echo /diagnostics_toplevel_state
```

`/diagnostics_toplevel_state` carries a single `DiagnosticStatus` with the level of the whole robot: it's the topic to watch from a supervisor node. Diagnostics update about once per second, so they don't replace a safety system: treat STALE, or no message at all, as a failure, and set the `critical` parameter of the aggregator to `true` to publish a degradation as soon as it happens.

### STALE items

Now stop the disk monitor with `Ctrl+C`. After about 5 seconds, the timeout of the analyzer, `Disk space` turns STALE in `rqt_robot_monitor`, with a question mark icon. The `Computer` group, and with it the root, turns to ERROR. Inside one analyzer, a group with some STALE items is in error, because part of what it watches has gone silent; it's STALE only when all its items are.

{% include figure popup=true image_path="/assets/images/tutorials/ros2_diagnostics/rqt_robot_monitor_stale.jpg" alt="rqt_robot_monitor after stopping disk_monitor: Disk space has a question mark icon and is listed in the Error Device panel with the message OK, while Computer and Robot are in error" caption="The disk monitor is stopped: Disk space is STALE, and it still shows its last message, OK. Computer and Robot are in error." %}

Look at the message of the STALE item: it's still `OK`. The aggregator changes the level of a silent item, but it keeps the last message it received, which is now out of date. The same happens on `/diagnostics_toplevel_state`:

```bash
ros2 topic echo /diagnostics_toplevel_state --once
```

```text
level: "\x02"
name: toplevel_state
message: '/Robot/Computer/Disk space: OK'
hardware_id: robot-pc
values:
- key: Path
  value: /
- key: Free space
  value: 127.6 GB (45.7 %)
- key: Total size
  value: 279.0 GB
---
```

The level is 2, ERROR, and the message names a STALE item, followed by its last message. Always read the level, not the message. Restart the disk monitor: a couple of seconds later, once the node is up, `Disk space` is back to its real level.

Between groups, the rule is different. If the disk monitor had its own analyzer, a `Storage` group next to `Computer`, stopping it would turn `Storage`, the root and the top-level state to STALE, not to ERROR. And when another item is in WARN, the root shows the WARN: a whole subsystem that went silent can hide behind an unrelated warning. A supervisor node should check the levels of the groups it depends on, on `/diagnostics_agg`, not only the top-level state.

Turning silence into a status is the most useful feature of the aggregator, and the reason to run it even on a small robot: a node that crashes, or hangs in a callback, stops publishing its diagnostics, and the aggregator makes that visible. On the raw `/diagnostics` topic, a crashed node simply disappears.

### Diagnostics in Foxglove

> :pushpin: **Note**: [Foxglove](https://foxglove.dev/){:target="_blank"} is a visualization and debugging tool for robotics data, an alternative to RViz2 and the rqt tools. It runs as a desktop app or in the browser, connects to a live robot or opens recorded bag files, and shows the data in panels that you arrange freely: images, plots, 3D views, logs and more. It needs a free account.

Foxglove has two panels for diagnostics, **Diagnostics – Summary** and **Diagnostics – Detail**. To use them on a live robot, install and start the Foxglove bridge, then open a **Foxglove WebSocket** connection to `ws://localhost:8765`, or to the address of the robot:

```bash
sudo apt install ros-${ROS_DISTRO}-foxglove-bridge
ros2 launch foxglove_bridge foxglove_bridge_launch.xml
```

The Summary panel lists every status, with its hardware ID before the name, and sorts the worst ones first. Click an item to open it in a Detail panel, which shows its message and all its values:

{% include figure popup=true image_path="/assets/images/tutorials/ros2_diagnostics/foxglove_diagnostics_detail.jpg" alt="Foxglove with a Diagnostics Detail panel for robot-pc: cpu_status_publisher: CPU temperature, CPU hot, with temperature, thresholds and sensor values; a Diagnostics Summary panel with the four statuses; and a Detail panel for CPU load with the load of each core" caption="Foxglove: the Summary panel at the top right, and two Detail panels, for the CPU temperature, in warning, and for the CPU load." %}

By default, both panels read `/diagnostics` directly, not `/diagnostics_agg`, so they also work on bag files recorded without the aggregator. Recording `/diagnostics` in every bag costs little bandwidth, and it tells you, afterwards, what the robot thought of itself when something went wrong.

The panels also apply their own stale timeout, 5 seconds in the settings of the panel: when we stop the disk monitor, `Disk space` goes to the top of the list, in gray, still with its last message.

{% include figure popup=true image_path="/assets/images/tutorials/ros2_diagnostics/foxglove_diagnostics_stale.jpg" alt="Foxglove Diagnostics Summary panel after stopping disk_monitor: robot-pc: disk_monitor: Disk space is at the top of the list with its last message, OK, in gray" caption="The disk monitor is stopped: Foxglove marks Disk space as stale, in gray, and moves it to the top." %}

Foxglove shows a silent node only while somebody watches the panel. A supervisor node that must react on its own still needs the aggregator and `/diagnostics_toplevel_state`.

## Ready-made CPU, memory and disk monitors

The CPU and the disk of the robot computer are so common to watch that the `diagnostic_common_diagnostics` package has ready-made Python nodes for them:

| Node                 | What it checks                                                                    |
| -------------------- | --------------------------------------------------------------------------------- |
| `cpu_monitor.py`     | CPU load                                                                          |
| `ram_monitor.py`     | Memory usage                                                                      |
| `hd_monitor.py`      | Free space of a disk                                                              |
| `sensors_monitor.py` | Temperatures, voltages and fans reported by the `sensors` command of `lm-sensors` |
| `ntp_monitor.py`     | Offset of the computer clock from an NTP server                                   |

Run them like any node, for example `ros2 run diagnostic_common_diagnostics ram_monitor.py`, and match them with an analyzer. Their node names end with the host name, like `ram_monitor_robot_pc`, and so do the names of some statuses: match them with `startswith` or `contains`, so that the configuration works on every computer. Check their parameters with `ros2 param list` while they run.

Our CPU and disk nodes were simple examples to learn the API. On a real robot, use the ready-made monitors for the computer, and write your own diagnostics for what only you know: your devices, your algorithms, your topics. `ntp_monitor.py` deserves a special mention, because the clocks of the computers of a robot must agree, as we saw in [ROS 2 on Multiple Machines: ROS_DOMAIN_ID and Discovery](/tutorials/ros2/ros2-multi-machine-networking/). It takes its options as command-line arguments, not parameters, and queries `0.pool.ntp.org` by default: on a robot without internet access, point it to a reachable server with `--ntp_hostname`.

## Writing good diagnostics

A few rules make diagnostics useful, instead of noise:

- **One status per component, not per value.** A camera driver should report "Front camera" with the frame rate, the exposure and the temperature as values, not three statuses. Split only when the parts fail independently.
- **WARN must be actionable, and rare.** A status that is yellow all the time trains everyone to ignore yellow. If a warning doesn't need anybody to do anything, it's a value, not a warning.
- **ERROR means "the data or the function can't be trusted"**, not "something unusual happened". A supervisor node may stop the robot on an ERROR.
- **Write the unit in every value**, and keep the keys stable: tools and logs compare them over time.
- **Keep the tasks fast**: they read state, they don't measure. Do the slow work in the node's own timers and callbacks, and let the task report the result.
- **Set the hardware ID**, so that the report tells you which physical unit to check.
- **Use a stable name for the node.** The names of the statuses, and so the configuration of the aggregator, depend on it. When you run the same node twice, in two namespaces, set `diagnostic_updater.use_fqn` to `true`, so that the names include the namespace and stay unique. The names then start with a slash and the namespace, like `/robot1/cpu_status_publisher: CPU temperature`: update the prefixes of the aggregator configuration too.

## Troubleshooting

**`rqt_robot_monitor` is empty.** It shows `/diagnostics_agg`, not `/diagnostics`: start the aggregator. To look at the raw topic without the aggregator, use `rqt_runtime_monitor`, `ros2 topic echo /diagnostics`, or Foxglove.

**Everything is in the `Other` group.** No analyzer matches the names. Remember that the updater adds the node name and a colon before the name of each task: print the real names with `ros2 topic echo /diagnostics | grep name:`, and check the prefixes of the configuration against them. Check also that the root of the YAML file is `analyzers`, the name of the aggregator node, otherwise none of the parameters reaches it.

**`diagnostic_updater: No HW_ID was set`** in the log. Call `setHardwareID()` in the constructor, with `none` if the node has no hardware.

**A Python node crashes with `AttributeError: 'NoneType' object has no attribute ...`.** A task doesn't return the status: add `return stat` at the end of every path of the function, error paths included.

**A status says `No message was set` and is in ERROR.** A task returned without calling `summary()`, on some path of its code. The updater starts every status as an error, so this is the safe failure.

**The frequency check reports a warning or an error, but the topic is published.** Check that `tick()` is called once for every message, right after `publish()`, and that the frequencies match the real rate. Remember the tolerance, and the first 10 seconds after the start, when the rate is always too low.

**The topic status flickers to WARN with `No data since last update.`** The updater runs faster than the topic, so some updates see no message: make the period of the updater longer than the period of the topic, with the `diagnostic_updater.period` parameter or in the constructor.

**The timestamp check reports a huge delay, about the current Unix time in seconds, but only in simulation.** The `TopicDiagnostic` uses the system clock: pass the clock of the node, `get_clock()`, to its constructor.

## Conclusion

Diagnostics turn "the robot doesn't work" into "the front camera runs at 8 Hz instead of 30". Each node reports its health on `/diagnostics` with a `DiagnosticArray`: one `DiagnosticStatus` per component, with a level, a message, a hardware ID and a list of values. `diagnostic_updater` does the publishing for you, in C++ and Python: you register tasks that fill a status with `summary()` and `add()`, and ready-made tasks like `TopicDiagnostic` check the rate and the timestamps of your topics. The aggregator groups the statuses into a tree of subsystems, computes the level of every group, and marks as STALE the items that stop reporting, so that even a crashed node is visible. `rqt_robot_monitor` and Foxglove show the result. Keep the tasks fast, the warnings rare and meaningful, and the names stable.

## Test your knowledge

**1. Which level does a node set for itself when its camera stops sending frames?**

- a) `STALE`
- b) `ERROR`
- c) `WARN`
- d) None: the aggregator detects it

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) <code>ERROR</code></strong><br>
The node is running, and it knows that its device doesn't work, so it reports an error. A node shouldn't set <code>STALE</code> for itself: the aggregator sets it when a status stops arriving, for example because the whole node crashed.
</details>

---

**2. Where should a node that needs the CPU temperature for a control decision read it from?**

- a) From the values of the `/diagnostics` topic
- b) From `/diagnostics_toplevel_state`
- c) From a typed topic, like `cpu_status`
- d) From the log of the node that measures it

<details>
<summary>Show correct answer</summary>
<br>
<strong>c) From a typed topic, like <code>cpu_status</code></strong><br>
The values of diagnostics are strings meant for humans and logs: their format can change, and they are published at a low rate. A node that uses a value for a decision needs a typed message, with a defined unit and rate.
</details>

---

**3. A Python diagnostic task ends without `return stat`. What happens?**

- a) Nothing: the updater uses the object it passed to the task
- b) The status is published with level OK
- c) The node crashes at its first update, because the task returned `None`
- d) The status is published with the message `No message was set`

<details>
<summary>Show correct answer</summary>
<br>
<strong>c) The node crashes at its first update, because the task returned <code>None</code></strong><br>
In Python, the updater uses the value returned by the task. In C++, the task receives a reference and returns nothing.
</details>

---

**4. A `TopicDiagnostic` has a minimum and maximum frequency of 10 Hz and a tolerance of 0.1. The topic is published at 9.5 Hz. What does the frequency check report?**

- a) OK
- b) WARN
- c) ERROR
- d) STALE

<details>
<summary>Show correct answer</summary>
<br>
<strong>a) OK</strong><br>
The tolerance widens the acceptable range to 9 to 11 Hz. Below 9 Hz or above 11 Hz, the check reports a warning; with no events in the whole window, an error.
</details>

---

**5. In the aggregator configuration, a `GenericAnalyzer` has `find_and_remove_prefix: [ 'disk_monitor' ]` and `path: Computer`, and the aggregator has `path: Robot`. How is the status `disk_monitor: Disk space` shown?**

- a) `/Robot/Computer/disk_monitor: Disk space`
- b) `/Robot/Computer/Disk space`
- c) `/Computer/Disk space`
- d) `/Robot/disk_monitor/Disk space`

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) <code>/Robot/Computer/Disk space</code></strong><br>
The root path of the aggregator, then the path of the analyzer, then the name of the status, without the matched prefix and the colon that follows it.
</details>

---

**6. Why do the C++ tasks of our node read `_last_status` instead of reading the sensors?**

- a) Because a task can't open files
- b) Because all the tasks run in one timer callback of the node, so a slow task delays the others and the other callbacks of the node
- c) Because the updater runs in a separate thread, which can't access the sensors
- d) To save memory

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) Because all the tasks run in one timer callback of the node, so a slow task delays the others and the other callbacks of the node</strong><br>
Tasks run in the executor of the node, like any callback. Measuring is the job of the node's own timers; a task only reports the result.
</details>

---

## What's next

Your robot can now tell you what's wrong with it. The next tutorial of this series shows how to start many configured nodes with a single command: [ROS 2 Python Launch Files and Launch Arguments](/tutorials/ros2/python-launch-explained/).

**Happy robotics programming!** :robot:
