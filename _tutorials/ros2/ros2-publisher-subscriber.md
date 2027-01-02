---
title: "ROS 2 Publisher and Subscriber in C++ and Python"
date: 2026-12-12 00:00:00 +01:00
last_modified_at: 2026-12-13 18:04:47 +01:00
short_title: "ROS 2 Publisher and Subscriber"
description: "Write a ROS 2 publisher and subscriber in C++ (rclcpp) and Python (rclpy): timers, callbacks, CMakeLists.txt, setup.py, and why a subscriber receives nothing."
excerpt: "Write a ROS 2 publisher and subscriber in C++ and Python that share your CPU temperature, test them with ros2 topic, and fix a subscriber that receives nothing."
author: "Walter Lucetti"
index: 1057
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/ros2/ros2-publisher-subscriber.jpg
  overlay_flip: true
  teaser: /assets/images/ros2/ros2-publisher-subscriber.jpg
  og_image_alt: "ROS 2 logo above the title ROS 2 Publisher and Subscriber in C++ and Python in glowing orange, with a publisher feeding two subscribers"
  actions:
    - label: "<i class='fas fa-globe'></i> Official ROS 2 Website"
      url: "https://www.ros.org/"
      target: _blank
    - label: "<i class='fas fa-book'></i> ROS 2 Topics Docs"
      url: "https://docs.ros.org/en/jazzy/Concepts/Basic/About-Topics.html"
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

Every programming course starts with "hello world", and in ROS 2 the hello world is a **publisher** and a **subscriber**: one node sends messages on a topic, another node receives them. If you have followed this series from the beginning, you may have noticed that we never wrote one. We started the `talker` and `listener` demo nodes in [Starting ROS 2 Nodes](/tutorials/ros2/starting-ros2-nodes/), and in [ROS 2 Workspaces, Packages and colcon Explained](/tutorials/ros2/ros2-workspaces-packages-colcon/) we built two packages whose `hello_node` only prints a line and exits. At the end of that tutorial I promised that writing real nodes would come later. This is that tutorial.

We will write the same two nodes in **C++** and in **Python**, side by side, inside the `my_cpp_pkg` and `my_py_pkg` packages we created last time. Instead of the classic string "Hello World", the publisher reads the **CPU temperature of your computer** and the subscriber warns you when it gets too hot. It is still a hello world, but not one of those you throw away after reading: as always in this series, the result is usable in a real case. The nodes publish real data, with a real message type and a timestamp, as a sensor driver would. Run the publisher on the main computer of your robot (a Jetson, a Raspberry Pi or an industrial PC), and any node, on the robot or on your laptop, can monitor its CPU temperature. For example, it can warn you before a heavy perception pipeline makes the CPU throttle.

By the end of this tutorial you will be able to:

- Explain what topics, publishers, subscribers and messages are, and how messages reach every subscriber.
- Write a publisher and a subscriber node in C++ with `rclcpp`, and in Python with `rclpy`.
- Register your nodes in `CMakeLists.txt`, `setup.py` and `package.xml`, and build them with colcon.
- Check what is happening with `ros2 topic list`, `info`, `echo`, `hz` and `pub`.
- Make a C++ node and a Python node talk to each other.
- Make a publisher skip its work when nobody subscribes to its topic.
- Diagnose the most common reasons why a subscriber receives nothing.

## Prerequisites

1. **ROS 2 installed**: follow my [Installing ROS 2](/tutorials/ros2/installing-ros2/) tutorial if needed. All the code in this tutorial was built, run and checked with the default linters on **Jazzy** and **Lyrical**; where the two distributions behave differently, I point it out.
2. **A workspace with the two packages** of [ROS 2 Workspaces, Packages and colcon Explained](/tutorials/ros2/ros2-workspaces-packages-colcon/). If you skipped it, these commands create them:

   ```bash
   mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
   ros2 pkg create --build-type ament_cmake --license Apache-2.0 \
     --dependencies rclcpp std_msgs --node-name hello_node my_cpp_pkg
   ros2 pkg create --build-type ament_python --license Apache-2.0 \
     --dependencies rclpy std_msgs --node-name hello_node my_py_pkg
   ```

3. **A Linux computer that exposes its CPU temperature**: any PC with an Intel or AMD CPU, an NVIDIA® Jetson, or a Raspberry Pi. It works inside Docker containers on a Linux host too. Virtual machines, including WSL2 and Docker Desktop on Windows and macOS, usually don't expose the sensors of the host: the publisher then reports an error and publishes nothing, but you can still follow the tutorial and test the subscriber with `ros2 topic pub`, as shown later.
4. **Basic C++ or Python knowledge**: classes, and, for C++, smart pointers and lambda functions. You can follow only the language you use; the two halves of the tutorial are independent.

## Topics, publishers and subscribers

A **topic** is a named channel that carries a stream of messages of one type. A node that sends messages on a topic owns a **publisher**; a node that receives them owns a **subscriber** (in the ROS 2 API it is called a *subscription*). The type of the messages, for example `sensor_msgs/msg/Temperature`, is a contract: every publisher and every subscriber of the topic agrees on the fields that a message contains.

The most important property of topics is that **publishers and subscribers never know each other**. The publisher does not send messages "to" a node: it sends them on a topic, and the middleware delivers a copy to every subscriber of that topic. There can be any number of publishers and subscribers on the same topic, in any language, in different processes, or on different machines. You can start and stop them in any order, and you can add a new subscriber, for example `ros2 topic echo`, without touching the publisher.

Click on the diagram below to expand it:

{% include figure popup=true image_path="/assets/images/tutorials/ros2_publisher_subscriber/publisher-topic-subscriber.svg" alt="Animated diagram of a C++ node named temperature_publisher that publishes on the /cpu_temperature topic, of type sensor_msgs/msg/Temperature. Each message, carrying a temperature value, travels from the publisher to the topic, which delivers a copy of it to three subscribers: a Python node named temperature_subscriber, the ros2 topic echo command, and any other node. A box lists the three conditions for a subscriber to receive the messages: same topic name, same message type, compatible QoS settings." caption="A publisher sends messages on a topic, and every subscriber of the topic receives a copy. The animation is slowed down: the real node publishes two messages per second." %}

The box at the bottom of the diagram is worth remembering now, because it will save you hours later: a subscriber receives the messages only if it uses the same **topic name** and the same **message type** as the publisher, and compatible **QoS settings** (Quality of Service: the delivery rules, such as reliability and queue size). When one of them doesn't, in most cases you get no error at all, just silence. We will come back to this in the troubleshooting section.

### Choosing the message type

Before writing any code, you need to choose the type of the messages. ROS 2 comes with many standard types, grouped in packages: `std_msgs` for the basic types, `geometry_msgs` for points, poses and velocities, `sensor_msgs` for the data of the most common sensors. `ros2 interface show` prints the definition of a type:

```bash
$ ros2 interface show sensor_msgs/msg/Temperature
# Single temperature reading.

std_msgs/Header header # timestamp is the time the temperature was measured
	builtin_interfaces/Time stamp
		int32 sec
		uint32 nanosec
	string frame_id
                             # frame_id is the location of the temperature reading

float64 temperature          # Measurement of the Temperature in Degrees Celsius.

float64 variance             # 0 is interpreted as variance unknown.
```

This is the type we will use. Besides the value, it has a `header`, which almost every sensor message has: a **timestamp** (when the temperature was measured) and a **frame_id** (where).

> :pushpin: **Note**: many hello world examples use `std_msgs/msg/String`. Run `ros2 interface show std_msgs/msg/String` and you will see that its own definition says it is deprecated, and recommends creating a semantically meaningful message instead. A type that says what the data is lets every tool, and every colleague, understand the topic without reading your code. Look for a standard type first; when none fits, you can define your own, which is the subject of a future tutorial in this series.

## Writing the nodes in C++

All the C++ code goes into the `my_cpp_pkg` package. We need two new source files, and a few lines in `package.xml` and `CMakeLists.txt`.

### The C++ publisher

Create the file `~/ros2_ws/src/my_cpp_pkg/src/temperature_publisher.cpp`:

```cpp
#include <chrono>
#include <filesystem>
#include <fstream>
#include <memory>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "sensor_msgs/msg/temperature.hpp"

using namespace std::chrono_literals;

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

class TemperaturePublisher : public rclcpp::Node
{
public:
  TemperaturePublisher()
  : Node("temperature_publisher"), _temperature_file(find_cpu_temperature_file())
  {
    if (_temperature_file.empty()) {
      RCLCPP_ERROR(get_logger(), "No CPU temperature sensor found");
    } else {
      RCLCPP_INFO(get_logger(), "Reading the CPU temperature from %s", _temperature_file.c_str());
    }

    _publisher = create_publisher<sensor_msgs::msg::Temperature>("cpu_temperature", 10);
    _timer = create_wall_timer(500ms, [this]() {publish_temperature();});
  }

private:
  void publish_temperature()
  {
    // The file contains the temperature in millidegrees Celsius, for example "45875"
    std::ifstream file(_temperature_file);
    long millidegrees = 0;
    if (!(file >> millidegrees)) {
      RCLCPP_ERROR_THROTTLE(get_logger(), *get_clock(), 5000, "Cannot read the CPU temperature");
      return;
    }

    sensor_msgs::msg::Temperature msg;
    msg.header.stamp = now();
    msg.header.frame_id = "cpu";
    msg.temperature = millidegrees / 1000.0;
    msg.variance = 0.0;  // 0 means "unknown"

    RCLCPP_INFO(get_logger(), "Publishing: %.1f °C", msg.temperature);
    _publisher->publish(msg);
  }

  std::filesystem::path _temperature_file;
  rclcpp::Publisher<sensor_msgs::msg::Temperature>::SharedPtr _publisher;
  rclcpp::TimerBase::SharedPtr _timer;
};

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<TemperaturePublisher>());
  rclcpp::shutdown();
  return 0;
}
```

Let's read it from top to bottom.

- **The message include file.** Each message type generates a C++ header file, whose name is the type name in *snake_case*: `Temperature` in the `sensor_msgs` package becomes `sensor_msgs/msg/temperature.hpp`, and the C++ type is `sensor_msgs::msg::Temperature`.
- **`find_cpu_temperature_file()`** is plain C++, not ROS 2. Linux exposes the hardware sensors as files in two places, and the temperatures are in millidegrees Celsius in both:
  - On PCs, the CPU driver is in `/sys/class/hwmon`: each `hwmonN` folder has a `name` file with the name of the driver, `coretemp` for Intel CPUs and `k10temp` for AMD CPUs, and a `temp1_input` file with the temperature. On AMD, `temp1` is the *Tctl* value used for fan control: on some older Ryzen and Threadripper models it is 10 to 27 °C higher than the real temperature, which the driver then reports in `temp2_input`, labeled `Tdie`.
  - On ARM boards such as the NVIDIA® Jetson and the Raspberry Pi, the CPU sensor is a *thermal zone* in `/sys/class/thermal`: each `thermal_zoneN` folder has a `type` file, `cpu-thermal` for the CPU on Raspberry Pi and recent Jetsons (Orin and newer), `CPU-therm` on older Jetsons, and a `temp` file with the temperature.

  Run `grep . /sys/class/hwmon/hwmon*/name /sys/class/thermal/thermal_zone*/type` to see the sensors of your computer, each with the folder it comes from; if yours uses another name, add it to the function.
- **The node is a class** that derives from `rclcpp::Node`. The constructor passes the **node name**, `temperature_publisher`, to the base class, and looks for the temperature file once, at startup. Writing nodes as classes is the recommended style: the publishers, timers and state of the node live together as members, and the same class can later become a [composable node](/tutorials/ros2/ros2-node-composition-explained/).
- **`create_publisher<sensor_msgs::msg::Temperature>("cpu_temperature", 10)`** creates the publisher. The template argument is the message type, the first argument is the topic name, and the second is the **history depth** of the default QoS profile: the publisher keeps the last 10 messages in its queue. The [ROS 2 QoS tutorial](/tutorials/ros2/understanding-ros2-qos/) explains this value and the other QoS policies in detail.
- **The topic name `cpu_temperature` has no leading slash**, so it is a *relative* name: ROS 2 resolves it inside the namespace of the node. Here the node has no namespace, so the full name is `/cpu_temperature`; if you start the node in the `/robot1` namespace, it becomes `/robot1/cpu_temperature`. Relative names let you run the same node in several namespaces without changing the code, which is why you should almost always use them. [ROS 2 Namespaces and Node Names Explained](/tutorials/ros2/understanding-ros2-namespace-node-name/) explains the mechanism.
- **`create_wall_timer(500ms, ...)`** calls the lambda function, the timer **callback**, every 500 ms, so the node publishes at 2 Hz. The `500ms` literal comes from `std::chrono_literals`. A wall timer uses the steady clock of the computer, which never jumps; `create_timer()` uses the clock of the node instead, which follows the simulation time when `use_sim_time` is set.
- **`publish_temperature()`** reads the sensor, fills a message and publishes it. `now()` returns the current time of the node clock, which becomes the timestamp of the measurement, and `frame_id` says where it was measured. `RCLCPP_INFO` writes a log line, both on the terminal and on the `/rosout` topic.
- **When the sensor cannot be read**, the callback publishes nothing and logs an error with `RCLCPP_ERROR_THROTTLE`, at most once every 5000 ms: without the throttle, the same error would fill the terminal twice per second. Publishing nothing is better than publishing a made-up value: a subscriber can't tell a fake 0 °C from a real one.
- **`_publisher` and `_timer` are members of the class**, not local variables of the constructor. This detail is critical, as we will see in the troubleshooting section.
- **`main()`** initializes ROS 2 with `rclcpp::init()`, creates the node, and calls `rclcpp::spin()`. Spinning means waiting for events, here the timer, and running the matching callbacks. `spin()` blocks until you press `Ctrl+C`; then `rclcpp::shutdown()` releases the resources.

> :bulb: **TIP**: why a lambda, and not `publish_temperature` directly? A member function can't be called without an object, so you can't pass it alone as a callback: it must be tied to `this`. Many examples, including the older official ROS 2 tutorials, do it with `std::bind`, from the `<functional>` header:
>
> ```cpp
> _timer = create_wall_timer(
>   500ms, std::bind(&TemperaturePublisher::publish_temperature, this));
> ```
>
> It works, but a lambda that captures `this` is the form preferred in modern C++: it is easier to read, and when something doesn't match, the compiler gives clearer errors. The difference is even more visible in the subscriber that we write next: with `std::bind`, its callback needs a placeholder for the message, `std::bind(&TemperatureSubscriber::temperature_callback, this, std::placeholders::_1)`, while the lambda simply names its parameter.

### The C++ subscriber

Create the file `~/ros2_ws/src/my_cpp_pkg/src/temperature_subscriber.cpp`:

```cpp
#include <memory>

#include "rclcpp/rclcpp.hpp"
#include "sensor_msgs/msg/temperature.hpp"

class TemperatureSubscriber : public rclcpp::Node
{
public:
  TemperatureSubscriber()
  : Node("temperature_subscriber")
  {
    _subscription = create_subscription<sensor_msgs::msg::Temperature>(
      "cpu_temperature", 10,
      [this](const sensor_msgs::msg::Temperature & msg) {temperature_callback(msg);});
  }

private:
  void temperature_callback(const sensor_msgs::msg::Temperature & msg)
  {
    if (msg.temperature > _max_temperature) {
      RCLCPP_WARN(get_logger(), "Too hot: %.1f °C", msg.temperature);
    } else {
      RCLCPP_INFO(get_logger(), "Received: %.1f °C", msg.temperature);
    }
  }

  rclcpp::Subscription<sensor_msgs::msg::Temperature>::SharedPtr _subscription;
  const double _max_temperature = 70.0;
};

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<TemperatureSubscriber>());
  rclcpp::shutdown();
  return 0;
}
```

The structure is the same as the publisher's, with one difference: there is no timer. A subscriber does nothing on its own; it waits.

- **`create_subscription<sensor_msgs::msg::Temperature>("cpu_temperature", 10, callback)`** subscribes to the topic. Topic name and message type must be the same as the publisher's, and `10` is again the history depth: the size of the queue where received messages wait for the callback.
- **The callback** is called by `spin()` once for every message received, with the message as its argument. Here it receives a `const` reference, the simplest form; `rclcpp` also accepts other signatures, for example a `std::shared_ptr` to the message, or a `std::unique_ptr` when you want to take ownership of it.
- **`RCLCPP_WARN`** logs at the `WARN` level when the temperature exceeds the threshold, so the line stands out in the terminal.

> :bulb: **TIP**: the threshold of 70 °C is hard-coded, which is never a good idea in a real node. [ROS 2 Parameters: YAML Files and Dynamic Reconfigure](/tutorials/ros2/configure-node-with-parameters/) shows how to turn it into a parameter that you can set from the command line or from a YAML file.

### Building the C++ nodes

The code includes `sensor_msgs`, so the package must declare it as a dependency. Add it to `~/ros2_ws/src/my_cpp_pkg/package.xml`, next to the dependencies we added when we created the package:

```xml
  <depend>rclcpp</depend>
  <depend>std_msgs</depend>
  <depend>sensor_msgs</depend>
```

Then tell CMake how to build and install the two executables. Add these lines to `~/ros2_ws/src/my_cpp_pkg/CMakeLists.txt`, before the `if(BUILD_TESTING)` block:

```cmake
find_package(sensor_msgs REQUIRED)

add_executable(temperature_publisher src/temperature_publisher.cpp)
target_link_libraries(temperature_publisher ${rclcpp_TARGETS} ${sensor_msgs_TARGETS})

add_executable(temperature_subscriber src/temperature_subscriber.cpp)
target_link_libraries(temperature_subscriber ${rclcpp_TARGETS} ${sensor_msgs_TARGETS})

install(TARGETS
  temperature_publisher
  temperature_subscriber
  DESTINATION lib/${PROJECT_NAME})
```

These are the same rules that `ros2 pkg create` generated for `hello_node`, which we analyzed in the previous tutorial: `find_package()` locates the dependency, `add_executable()` compiles the source file, `target_link_libraries()` links it to `rclcpp` and `sensor_msgs`, and `install()` copies the executables to where `ros2 run` looks for them. I use the `target_link_libraries()` form instead of `ament_target_dependencies()` because it works on both Jazzy and Lyrical, as explained in the [note for Lyrical users](/tutorials/ros2/ros2-workspaces-packages-colcon/#a-c-package) of that tutorial.

`sensor_msgs` is part of every ROS 2 installation, so there is nothing to install. With a less common dependency, run `rosdep install --from-paths src --ignore-src -y` from the root of the workspace, as we saw last time. Now build the package:

```bash
cd ~/ros2_ws
colcon build --symlink-install --packages-select my_cpp_pkg
```

```bash
Starting >>> my_cpp_pkg
Finished <<< my_cpp_pkg [8.94s]

Summary: 1 package finished [9.06s]
```

### Running the C++ nodes

Open a new terminal, source the workspace, and start the publisher:

```bash
source ~/ros2_ws/install/setup.bash
ros2 run my_cpp_pkg temperature_publisher
```

```bash
[INFO] [1797031959.138378774] [temperature_publisher]: Reading the CPU temperature from /sys/class/hwmon/hwmon3/temp1_input
[INFO] [1797031959.646974350] [temperature_publisher]: Publishing: 41.0 °C
[INFO] [1797031960.147127781] [temperature_publisher]: Publishing: 40.8 °C
[INFO] [1797031960.646818442] [temperature_publisher]: Publishing: 40.5 °C
[...]
```

In a second terminal, start the subscriber:

```bash
source ~/ros2_ws/install/setup.bash
ros2 run my_cpp_pkg temperature_subscriber
```

```bash
[INFO] [1797031961.241168332] [temperature_subscriber]: Received: 40.2 °C
[INFO] [1797031961.647733692] [temperature_subscriber]: Received: 40.0 °C
[INFO] [1797031962.147754494] [temperature_subscriber]: Received: 39.9 °C
[INFO] [1797031962.647644622] [temperature_subscriber]: Received: 39.6 °C
[...]
```

Your first two ROS 2 nodes are talking to each other. Notice that the subscriber does not receive the messages published before it started: with the default QoS settings, a message is delivered only to the subscribers that the publisher has already discovered when it is published. Unless your CPU is working hard, you will see only `INFO` lines; we will make the subscriber print its warning later, with a fake message. Stop both nodes with `Ctrl+C` before moving on to Python.

## Writing the nodes in Python

The Python nodes go into the `my_py_pkg` package. The concepts are exactly the same, so I will focus on what is different.

### The Python publisher

Create the file `~/ros2_ws/src/my_py_pkg/my_py_pkg/temperature_publisher.py`:

```python
from pathlib import Path

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import Temperature


def read_word(file):
    """Return the content of a text file, or an empty string if it cannot be read."""
    try:
        return file.read_text().strip()
    except OSError:
        return ''


def find_cpu_temperature_file():
    """Return the file that reports the CPU temperature, or None if there is none."""
    # Intel and AMD CPUs: the coretemp and k10temp hardware monitoring drivers
    for hwmon in Path('/sys/class/hwmon').glob('hwmon*'):
        if read_word(hwmon / 'name') in ('coretemp', 'k10temp'):
            return hwmon / 'temp1_input'
    # NVIDIA Jetson and Raspberry Pi: the CPU thermal zone
    for zone in Path('/sys/class/thermal').glob('thermal_zone*'):
        if read_word(zone / 'type') in ('cpu-thermal', 'CPU-therm'):
            return zone / 'temp'
    return None


class TemperaturePublisher(Node):

    def __init__(self):
        super().__init__('temperature_publisher')
        self._temperature_file = find_cpu_temperature_file()
        if self._temperature_file is None:
            self.get_logger().error('No CPU temperature sensor found')
        else:
            self.get_logger().info(
                f'Reading the CPU temperature from {self._temperature_file}')

        self._publisher = self.create_publisher(Temperature, 'cpu_temperature', 10)
        self._timer = self.create_timer(0.5, self.publish_temperature)

    def read_cpu_temperature(self):
        """Return the CPU temperature in degrees Celsius, or None if it cannot be read."""
        if self._temperature_file is None:
            return None
        try:
            # The file contains the temperature in millidegrees Celsius, for example "45875"
            return int(self._temperature_file.read_text()) / 1000.0
        except (OSError, ValueError):
            return None

    def publish_temperature(self):
        temperature = self.read_cpu_temperature()
        if temperature is None:
            self.get_logger().error(
                'Cannot read the CPU temperature', throttle_duration_sec=5.0)
            return

        msg = Temperature()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'cpu'
        msg.temperature = temperature
        msg.variance = 0.0  # 0 means "unknown"

        self.get_logger().info(f'Publishing: {msg.temperature:.1f} °C')
        self._publisher.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = TemperaturePublisher()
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

The differences from the C++ version:

- **The message class** is imported from the `msg` module of its package: `from sensor_msgs.msg import Temperature`.
- **Reading the sensor** uses `pathlib`, and `read_cpu_temperature()` returns `None` when it fails, so that `publish_temperature()` can skip the message.
- **`create_publisher(Temperature, 'cpu_temperature', 10)`** takes the message type as its first argument, instead of a template argument.
- **`create_timer(0.5, self.publish_temperature)`** takes the period in seconds. Unlike `create_wall_timer()` in C++, it uses the clock of the node. The callback is passed directly: `self.publish_temperature` is a *bound method*, which already carries `self`, so no lambda is needed.
- **The throttled error** is a parameter of the logger call: `throttle_duration_sec=5.0`.
- **The timestamp** needs one more step: `self.get_clock().now()` returns an `rclpy` `Time` object, and `to_msg()` converts it into the `builtin_interfaces/msg/Time` type of the header field.
- **The attributes of the node start with an underscore**, like the members of the C++ class. In Python, a leading underscore is the convention for attributes that are internal to a class. In C++ it is only a naming style, and a safe one as long as the underscore is followed by a lowercase letter: names that start with an underscore and an uppercase letter, or that contain a double underscore, are reserved for the compiler and the standard library.

The `main()` function deserves a closer look, because it is where many Python examples fall short. When you press `Ctrl+C`, `rclpy.spin()` raises `KeyboardInterrupt`: without the `try` block, your terminal fills with a traceback, even though nothing went wrong. When the node is stopped from outside instead, for example with a `SIGTERM`, it raises `ExternalShutdownException`. Catching both makes the node exit cleanly. In the `finally` block, `destroy_node()` releases the node, and `rclpy.try_shutdown()` shuts ROS 2 down only if it is still running. On Jazzy, a plain `rclpy.shutdown()` would raise an error here after a `Ctrl+C`, because the `Ctrl+C` has already shut ROS 2 down.

> :pushpin: **Note for Lyrical users**: in Lyrical, `rclpy.init()` can also be used as a context manager, `with rclpy.init(args=args):`, which shuts ROS 2 down automatically at the end of the block. The demo nodes of Lyrical use it, but it does not exist in Jazzy, where the same code fails with `TypeError: 'NoneType' object does not support the context manager protocol`. The version above works on both distributions.
>
> Also, the `rclpy` version shipped with Lyrical at the time of writing (10.0.11) has a bug: when the node is stopped with `SIGTERM` instead of `Ctrl+C`, for example by `docker stop`, `rclpy.spin()` raises an `RCLError` instead of `ExternalShutdownException`, and you get a traceback anyway. It is tracked in [ros2/rclpy#1731](https://github.com/ros2/rclpy/issues/1731){:target="_blank"}. `Ctrl+C` works correctly.

### The Python subscriber

Create the file `~/ros2_ws/src/my_py_pkg/my_py_pkg/temperature_subscriber.py`:

```python
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import Temperature


class TemperatureSubscriber(Node):

    def __init__(self):
        super().__init__('temperature_subscriber')
        self._subscription = self.create_subscription(
            Temperature, 'cpu_temperature', self.temperature_callback, 10)
        self._max_temperature = 70.0

    def temperature_callback(self, msg):
        if msg.temperature > self._max_temperature:
            self.get_logger().warning(f'Too hot: {msg.temperature:.1f} °C')
        else:
            self.get_logger().info(f'Received: {msg.temperature:.1f} °C')


def main(args=None):
    rclpy.init(args=args)
    node = TemperatureSubscriber()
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

`create_subscription()` takes the message type, the topic name, the callback and the history depth. Mind the order: in Python the callback comes **before** the depth, while in C++ it comes after.

### Building the Python nodes

Add the dependency to `~/ros2_ws/src/my_py_pkg/package.xml`:

```xml
  <depend>rclpy</depend>
  <depend>std_msgs</depend>
  <exec_depend>sensor_msgs</exec_depend>
```

A Python package is not compiled, so it needs `sensor_msgs` only at run time, when the node imports it: that's what `<exec_depend>` means. A `<depend>` would work too, but it says more than is needed. The C++ package uses `<depend>` because it needs `sensor_msgs` both to compile and to run.

Then declare the two executables in the `entry_points` section of `~/ros2_ws/src/my_py_pkg/setup.py`:

```python
    entry_points={
        'console_scripts': [
            'hello_node = my_py_pkg.hello_node:main',
            'temperature_publisher = my_py_pkg.temperature_publisher:main',
            'temperature_subscriber = my_py_pkg.temperature_subscriber:main',
        ],
    },
```

Each line creates an executable with the name on the left, which calls the `main()` function of the module on the right. As we saw in the previous tutorial, new entry points are created only by `colcon build`, even with `--symlink-install`, so build the package:

```bash
cd ~/ros2_ws
colcon build --symlink-install --packages-select my_py_pkg
```

Thanks to `--symlink-install`, from now on you can edit the two Python files and run them again without rebuilding.

## C++ and Python together

Now the interesting part. Start the **C++ publisher** in one terminal, and the **Python subscriber** in another:

```bash
ros2 run my_cpp_pkg temperature_publisher
```

```bash
ros2 run my_py_pkg temperature_subscriber
```

```bash
[INFO] [1797032067.349673229] [temperature_subscriber]: Received: 35.8 °C
[INFO] [1797032067.788547837] [temperature_subscriber]: Received: 35.8 °C
[INFO] [1797032068.287485957] [temperature_subscriber]: Received: 35.8 °C
[...]
```

It works without any change, and the reverse combination works too. The topic does not care about the language of its endpoints: messages travel through the middleware in a format defined by the message type, not by `rclcpp` or `rclpy`. This is what lets you write the performance-critical nodes of a robot in C++ and the high-level logic in Python, and make them work together.

The machine doesn't matter either: run the publisher on the robot and the subscriber on your laptop, and it works the same way, as long as the two machines can discover each other. If they can't, [ROS 2 on Multiple Machines](/tutorials/ros2/ros2-multi-machine-networking/) explains why, and how to fix it.

> :pushpin: **Note**: you can also run both subscribers, the C++ one and the Python one, at the same time. They both receive every message, but they have the same node name, and `ros2 node list` warns you: `WARNING: Be aware that there are nodes in the graph that share an exact name, which can have unintended side effects.` Give one of them a different name when you start it, with `--ros-args -r __node:=temperature_subscriber_py`.

## Inspecting topics from the command line

The `ros2 topic` command lets you check what your nodes are doing without writing any code. With the publisher and the subscriber running, open a third terminal.

`ros2 topic list -t` lists the topics and their types. By default, every node creates `/parameter_events` and `/rosout`:

```bash
$ ros2 topic list -t
/cpu_temperature [sensor_msgs/msg/Temperature]
/parameter_events [rcl_interfaces/msg/ParameterEvent]
/rosout [rcl_interfaces/msg/Log]
```

`ros2 topic info` shows how many publishers and subscribers the topic has. Add `-v` to see the name, the node and the QoS settings of each one:

```bash
$ ros2 topic info /cpu_temperature
Type: sensor_msgs/msg/Temperature
Publisher count: 1
Subscription count: 1
```

`ros2 topic echo` subscribes to the topic and prints the messages; `--once` stops after the first one:

```bash
$ ros2 topic echo --once /cpu_temperature
header:
  stamp:
    sec: 1797031966
    nanosec: 147031897
  frame_id: cpu
temperature: 38.5
variance: 0.0
---
```

`ros2 topic hz` measures the publishing rate. Here it confirms our 2 Hz timer:

```bash
$ ros2 topic hz /cpu_temperature
average rate: 2.000
	min: 0.500s max: 0.500s std dev: 0.00004s window: 5
```

Finally, `ros2 topic pub` publishes messages from the command line, which is the fastest way to test a subscriber without its publisher. Stop the publisher and send a single message, written in YAML:

```bash
$ ros2 topic pub --once /cpu_temperature sensor_msgs/msg/Temperature "{temperature: 90.0}"
publisher: beginning loop
publishing #1: sensor_msgs.msg.Temperature(header=std_msgs.msg.Header(stamp=builtin_interfaces.msg.Time(sec=0, nanosec=0), frame_id=''), temperature=90.0, variance=0.0)
```

The fields you don't specify keep their default value, zero or an empty string. The subscriber reacts immediately:

```bash
[WARN] [1797032075.044068356] [temperature_subscriber]: Too hot: 90.0 °C
```

These are only the essential commands. A future tutorial in this series will be dedicated to the command-line tools for debugging a ROS 2 system.

## Publishing only when someone is listening

Our publisher reads the sensor and publishes twice per second, even when no node subscribes to the topic. For a CPU temperature this costs almost nothing, but many publishers do heavy work to create each message: an object detector runs a neural network on every camera frame, a depth node computes a point cloud, a visual odometry node extracts and tracks features. If nobody subscribes to the result, all that CPU and GPU time is wasted, the processor heats up, and on a battery-powered robot the mission gets shorter.

A publisher knows how many subscriptions it is connected to: `get_subscription_count()` returns their number. Check it at the start of the timer callback, and skip all the work when nobody is listening. In the C++ publisher, add four lines at the top of `publish_temperature()`:

```cpp
  void publish_temperature()
  {
    // Nobody is listening: don't read the sensor, don't publish
    if (_publisher->get_subscription_count() == 0) {
      return;
    }

    // The file contains the temperature in millidegrees Celsius, for example "45875"
    std::ifstream file(_temperature_file);
    // [...] the rest is unchanged
```

The Python version is the same, at the top of `publish_temperature()`:

```python
    def publish_temperature(self):
        # Nobody is listening: don't read the sensor, don't publish
        if self._publisher.get_subscription_count() == 0:
            return

        temperature = self.read_cpu_temperature()
        # [...] the rest is unchanged
```

Rebuild the C++ package with `colcon build --packages-select my_cpp_pkg`; the Python file needs no rebuild, thanks to `--symlink-install`. Then start the publisher alone: it prints the path of the sensor, and then nothing. In a second terminal, start a subscriber, for example `ros2 topic echo /cpu_temperature`, and the publisher wakes up. Stop `ros2 topic echo` with `Ctrl+C`, and it goes quiet again. Look at the timestamps: four seconds pass between the first line and the second, before `ros2 topic echo` starts, and after the last line the publisher stays silent until the next subscriber arrives:

```bash
[INFO] [1797180901.938683093] [temperature_publisher]: Reading the CPU temperature from /sys/class/hwmon/hwmon3/temp1_input
[INFO] [1797180905.940855749] [temperature_publisher]: Publishing: 65.8 °C
[INFO] [1797180906.440858893] [temperature_publisher]: Publishing: 65.5 °C
[INFO] [1797180906.940893537] [temperature_publisher]: Publishing: 65.2 °C
[INFO] [1797180907.441067316] [temperature_publisher]: Publishing: 65.4 °C
```

A few things to keep in mind:

- **Put the check before the heavy work**, not just before `publish()`. Publishing a message that nobody receives is already cheap: the saving comes from skipping the sensor reading, the inference, or the image processing that produces it.
- **Every subscription counts**, including the debugging tools: `ros2 topic echo`, `ros2 topic hz`, `ros2 bag record` and RViz all wake up the processing while they run.
- **Only connected subscriptions count.** A subscription with incompatible QoS settings is not counted, and wouldn't receive the messages anyway.
- **Don't use it for messages that must wait for late subscribers.** With `TRANSIENT_LOCAL` durability, the publisher keeps its last messages for the subscribers that start later: if it never publishes, there is nothing to keep.

> :bulb: **TIP**: checking the count in the timer callback is the simplest solution, but the timer still wakes up twice per second. When starting the work is itself expensive, for example opening a camera or loading a neural network on the GPU, you can react to subscriptions instead: a publisher can register a *matched* event callback, which ROS 2 calls every time a subscription connects or disconnects, with the current number of subscriptions. In C++ it is the `event_callbacks.matched_callback` field of the `rclcpp::PublisherOptions` passed to `create_publisher()`; in Python it is `PublisherEventCallbacks(matched=...)`, from `rclpy.event_handler`, passed as the `event_callbacks` argument. Start the work when the count goes from 0 to 1, and stop it when it goes back to 0.

## Troubleshooting: "my subscriber receives nothing"

Remember the three conditions of the diagram? Most silent subscribers break one of them, usually without any error message. Go through these checks in order.

1. **The topic names are different.** A typo, a missing namespace, or a leading slash where there shouldn't be one, and the publisher and the subscriber are on two different topics. `ros2 topic list` shows both names, and `ros2 topic info` on each shows a publisher with no subscription, or the reverse. Fix the code, or redirect one of the two with a **remapping**, which needs no rebuild. For example, if a publisher uses `cpu_temp` instead of `cpu_temperature`:

   ```bash
   ros2 run my_cpp_pkg temperature_subscriber --ros-args -r cpu_temperature:=cpu_temp
   ```

2. **The message types are different.** Two nodes can use the same topic name with different types, and they simply ignore each other. `ros2 topic list -t` gives it away, because it shows more than one type for the same topic:

   ```bash
   $ ros2 topic list -t
   /cpu_temperature [sensor_msgs/msg/Temperature, std_msgs/msg/String]
   ```

3. **The QoS settings are incompatible.** This is the only case where ROS 2 warns you. For example, a publisher that offers `BEST_EFFORT` reliability (messages may be lost) does not match a subscriber that requests `RELIABLE` (every message must arrive), which is the default. The subscriber logs:

   ```bash
   [WARN] [1797029741.964396780] [temperature_subscriber]: New publisher discovered on topic '/cpu_temperature', offering incompatible QoS. No messages will be sent to it. Last incompatible policy: RELIABILITY_QOS_POLICY
   ```

   [ROS 2 QoS Profiles and Compatibility Explained](/tutorials/ros2/understanding-ros2-qos/) has the full compatibility tables. Use `ros2 topic info -v` to compare the QoS of the two sides.

4. **C++ only: the subscription, or the publisher, or the timer, is a local variable.** This is the classic C++ mistake:

   ```cpp
   TemperatureSubscriber()
   : Node("temperature_subscriber")
   {
     // WRONG: the subscription is destroyed at the end of the constructor
     auto subscription = create_subscription<sensor_msgs::msg::Temperature>(
       "cpu_temperature", 10,
       [this](const sensor_msgs::msg::Temperature & msg) {temperature_callback(msg);});
   }
   ```

   The code compiles and runs without errors, but `create_subscription()` returns a shared pointer, and when the last copy of it goes out of scope, the subscription is destroyed. The callback is never called, and `ros2 topic info` does not count the subscriber. The same happens to a publisher or a timer stored in a local variable. Always store them as members of the class. In Python this mistake does no harm, because the node keeps a reference to everything it creates, but storing them as attributes is still good practice.

5. **The node is not spinning.** Callbacks run only while an [executor](/tutorials/ros2/ros2-executors-callback-groups/) spins the node, for example inside `spin()`. If `main()` never reaches it, for example because the constructor of the node waits in a loop for something to happen, timers and subscriptions are created but never serviced.

6. **The subscriber started late.** As we saw, with the default QoS settings a subscriber receives only the messages published after it was discovered by the publisher. A message published once, at startup, is lost for every subscriber that starts later. If late subscribers must receive the last message, the publisher and the subscriber need `TRANSIENT_LOCAL` durability, explained in the QoS tutorial.

7. **The nodes don't discover each other.** This can happen even in two terminals of the same machine, when their environments differ. Check that both use the same `ROS_DOMAIN_ID`, `ROS_AUTOMATIC_DISCOVERY_RANGE` and `RMW_IMPLEMENTATION`. On different machines or Docker containers, also check that they run the [same ROS 2 distribution](/tutorials/ros2/ros2-multi-machine-networking/#the-same-distribution-on-every-machine), and that discovery works, following the checklist in [ROS 2 on Multiple Machines](/tutorials/ros2/ros2-multi-machine-networking/).

## Conclusion

In this tutorial we wrote the hello world of ROS 2, twice. A **publisher** sends messages on a **topic**, and every **subscriber** of the topic receives a copy, without the two ever knowing each other. In both C++ and Python, a node is a class that creates its publishers, subscriptions and timers in the constructor, and `spin()` runs their callbacks. We registered the executables in `CMakeLists.txt` and `setup.py`, declared the `sensor_msgs` dependency in `package.xml`, and saw that a C++ node and a Python node communicate with no extra effort. With `get_subscription_count()`, a publisher can skip its work, and save CPU, GPU and energy, when nobody is listening. Finally, when a subscriber stays silent, check the topic name, the message type and the QoS settings, and in C++ make sure your publishers, subscriptions and timers are members of the class. Topics are one-way: when a node must ask another node to do something and know how it went, it needs a service or an action, explained in [ROS 2 Services and Actions in C++ and Python](/tutorials/ros2/ros2-services-actions/).

## Test your knowledge

**1. In the C++ call `create_publisher<sensor_msgs::msg::Temperature>("cpu_temperature", 10)`, what does `10` mean?**

- a) The publishing rate, in Hz
- b) The history depth of the default QoS profile: the publisher keeps the last 10 messages in its queue
- c) The maximum number of subscribers
- d) The timeout, in seconds, to wait for a subscriber

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) The history depth of the default QoS profile: the publisher keeps the last 10 messages in its queue</strong><br>
The publishing rate is decided by your code, in this tutorial by a 500 ms timer. The number of subscribers is never limited by the publisher. The depth is one of the QoS settings, explained in detail in the QoS tutorial.
</details>

---

**2. In the constructor of a C++ node, you write `auto sub = create_subscription<...>(...)` instead of storing the subscription in a member. What happens?**

- a) A compile error
- b) The node works normally
- c) The callback is never called, without any error, because the subscription is destroyed at the end of the constructor
- d) An exception is thrown at run time

<details>
<summary>Show correct answer</summary>
<br>
<strong>c) The callback is never called, without any error, because the subscription is destroyed at the end of the constructor</strong><br>
<code>create_subscription()</code> returns a <code>std::shared_ptr</code>. When the local variable goes out of scope, the last copy of the pointer is released and the subscription is destroyed. Publishers and timers behave the same way: always store them as members of the class.
</details>

---

**3. Which statements about topics are correct? (select all that apply)**

- a) A publisher and its subscribers must be written in the same language
- b) A topic can have several publishers and several subscribers
- c) A subscriber receives the messages only if it uses the same topic name and message type as the publisher, and compatible QoS settings
- d) The publisher must be started before the subscriber
- e) `ros2 topic echo` can be used as a subscriber to test a publisher

<details>
<summary>Show correct answers</summary>
<br>
<strong>b, c, e</strong><br>
Publishers and subscribers never know each other: there can be any number of them, in any language (a is wrong), and they can be started in any order (d is wrong). A subscriber started later simply misses the messages published before it was discovered.
</details>

---

**4. What does `rclcpp::spin(node)` (or `rclpy.spin(node)`) do?**

- a) It starts a new thread for every callback of the node
- b) It waits for events, such as timers and incoming messages, and runs the matching callbacks, until ROS 2 is shut down
- c) It publishes all the queued messages once, and returns
- d) It creates the node and registers it in the ROS 2 graph

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) It waits for events, such as timers and incoming messages, and runs the matching callbacks, until ROS 2 is shut down</strong><br>
Callbacks run only while an executor spins the node, in the thread that calls <code>spin()</code>. A node that never spins creates its publishers, subscriptions and timers, but never services them.
</details>

---

**5. `ros2 topic list -t` prints `/cpu_temperature [sensor_msgs/msg/Temperature, std_msgs/msg/String]`. What does it mean?**

- a) Nothing special: a topic can carry messages of several types
- b) Some nodes use `/cpu_temperature` with a different type: endpoints with different types don't communicate
- c) The QoS settings of the publisher and the subscriber are incompatible
- d) Two nodes have the same name

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) Some nodes use <code>/cpu_temperature</code> with a different type: endpoints with different types don't communicate</strong><br>
A topic is meant to carry one type. When two types appear, the publishers and subscribers of one type ignore those of the other, without any error. Find the node with the wrong type with <code>ros2 topic info -v /cpu_temperature</code>.
</details>

---

**6. Why does this tutorial use `sensor_msgs/msg/Temperature` instead of the classic `std_msgs/msg/String`? (select all that apply)**

- a) The definition of `std_msgs/msg/String` says it is deprecated, and recommends a semantically meaningful message
- b) A semantically meaningful type tells every tool and every developer what the data is
- c) `sensor_msgs/msg/Temperature` carries a header with a timestamp and a frame ID
- d) `std_msgs/msg/String` cannot be used from Python

<details>
<summary>Show correct answers</summary>
<br>
<strong>a, b, c</strong><br>
<code>std_msgs/msg/String</code> works in both C++ and Python (d is wrong), but its own definition marks it as deprecated. A meaningful type with a header documents the data, and the timestamp tells the subscriber when the value was measured.
</details>

---

**7. A node runs an object detector on every camera frame and publishes the detections. How do you avoid running the detector when no node uses the detections?**

- a) Publish with a history depth of 0
- b) At the start of the callback, check the publisher's `get_subscription_count()`, and skip the detection when it is 0
- c) Nothing to do: ROS 2 doesn't call the callback when the topic has no subscribers
- d) Call `publish()` anyway: a message with no subscribers is never processed

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) At the start of the callback, check the publisher's <code>get_subscription_count()</code>, and skip the detection when it is 0</strong><br>
ROS 2 keeps calling the timer or camera callback whatever the number of subscribers (c is wrong). The expensive part is the detection that creates the message, not <code>publish()</code> itself (d is wrong), so the check must come before it. Remember that debugging tools such as <code>ros2 topic echo</code> count as subscribers too.
</details>

---

## What's next

Your nodes can now talk to each other. The next tutorial in this series looks at what happens under the hood, between `publish()` and the callback: [ROS 2 Middleware Explained: DDS, Zenoh and RMW](/tutorials/ros2/understanding-ros2-middleware/).

**Happy robotics programming!** :robot:
