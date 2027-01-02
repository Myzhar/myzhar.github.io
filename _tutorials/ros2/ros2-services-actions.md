---
title: "ROS 2 Services and Actions in C++ and Python"
last_modified_at: 2026-12-19 00:38:59 +01:00
date: 2026-12-12 21:00:00 +01:00
short_title: "ROS 2 Services and Actions"
description: "ROS 2 services and actions in C++ and Python: service vs action, when to use each, servers and clients, feedback, cancel, and why a client waits forever."
excerpt: "Topic, service or action? Learn when to use each, then write service and action servers and clients in C++ and Python, with a real CPU stress test."
author: "Walter Lucetti"
index: 1085
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/ros2/ros2-services-actions.jpg
  overlay_flip: true
  teaser: /assets/images/ros2/ros2-services-actions.jpg
  og_image_alt: "ROS 2 logo above the title ROS 2 Services and Actions in C++ and Python in glowing purple, with request, response, goal, feedback and result"
  actions:
    - label: "<i class='fas fa-globe'></i> Official ROS 2 Website"
      url: "https://www.ros.org/"
      target: _blank
    - label: "<i class='fas fa-book'></i> ROS 2 Services Docs"
      url: "https://docs.ros.org/en/jazzy/Concepts/Basic/About-Services.html"
      target: _blank
    - label: "<i class='fas fa-book'></i> ROS 2 Actions Docs"
      url: "https://docs.ros.org/en/jazzy/Concepts/Basic/About-Actions.html"
      target: _blank
layout: single
classes: single
categories:
  - "Tutorials"
pinned_tags:
  - "Topics, Services & Actions"
tags:
  - "ROS 2"
  - "C++"
  - "Python"
  - "Topics, Services & Actions"
---

## Introduction

In [ROS 2 Publisher and Subscriber in C++ and Python](/tutorials/ros2/ros2-publisher-subscriber/) we wrote two nodes that talk through a **topic**: the publisher sends the CPU temperature twice per second, and anyone who is interested listens. Topics are perfect for streams of data, but they can't do everything. A topic has no answer: the publisher never knows if someone received the message, and a subscriber can't ask the publisher for anything.

Very often a node needs to ask another node to **do something**, and to know how it went: "save the map", "calibrate the camera", "is the sensor working?", "drive to the charging station". ROS 2 has two more communication patterns for this: **services** and **actions**. They look similar: both have a client that asks and a server that does the work. Choosing the wrong one is one of the most common design mistakes in ROS 2 systems. So this tutorial starts with the difference between the two, and with simple rules to decide which one to use. Then we write real nodes, in both C++ and Python.

As in the publisher and subscriber tutorial, the example is usable in a real case. We write a **CPU stress test** for the computer of your robot: a node that keeps all the CPU cores busy for a given time, reports the CPU temperature while it runs, and can be stopped at any moment. It offers a service, to check the temperature sensor before starting, and an action, to run the test. A stress test is how you find out whether a Jetson inside its enclosure, or the industrial PC under the deck, can run your perception pipeline at full load without overheating and slowing down.

By the end of this tutorial you will be able to:

- Explain what services and actions are, and how they differ from topics and from each other.
- Choose between a topic, a service and an action for a given task.
- Define an action interface in a `.action` file.
- Write a service server and client, and an action server and client, in C++ with `rclcpp` and `rclcpp_action`, and in Python with `rclpy`.
- Send goals, receive feedback, cancel goals and read results, from your code and from the command line.
- Diagnose a client that waits forever, a server that doesn't answer, and a goal that never stops.

## Prerequisites

1. **ROS 2 installed**: follow my [Install ROS 2 on Ubuntu: Jazzy, Lyrical and Humble](/tutorials/ros2/installing-ros2/) tutorial if needed. All the code in this tutorial was built, run and checked with the default linters on **Jazzy** and **Lyrical**; where the two distributions behave differently, I point it out.
2. **The workspace of the previous tutorials**, with the `my_cpp_pkg` and `my_py_pkg` packages of [ROS 2 Workspaces, Packages and colcon Explained](/tutorials/ros2/ros2-workspaces-packages-colcon/). If you skipped it, these commands create them:

   ```bash
   mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
   ros2 pkg create --build-type ament_cmake --license Apache-2.0 \
     --dependencies rclcpp std_msgs --node-name hello_node my_cpp_pkg
   ros2 pkg create --build-type ament_python --license Apache-2.0 \
     --dependencies rclpy std_msgs --node-name hello_node my_py_pkg
   ```

3. **How to write a node**, from [ROS 2 Publisher and Subscriber in C++ and Python](/tutorials/ros2/ros2-publisher-subscriber/): node classes, callbacks and `spin()`. I don't repeat those explanations here. We also reuse its code to read the CPU temperature, so the same note applies: you need a Linux computer that exposes its CPU temperature (a PC with an Intel or AMD CPU, an NVIDIA® Jetson or a Raspberry Pi). In a virtual machine, the sensor check fails and the server rejects every goal: send one with `ros2 action send_goal` to see a rejection.
4. **Parameters**: the client reads its settings from two parameters, as explained in [ROS 2 Parameters: YAML Files and Dynamic Reconfigure](/tutorials/ros2/configure-node-with-parameters/).

> :warning: **Caution**: a stress test makes the CPU hot on purpose. Modern CPUs protect themselves by reducing their frequency when they reach their maximum temperature, so you won't damage a computer with a working cooling system. Still, don't leave a long test unattended on a board with no heatsink, or on a robot whose cooling you haven't checked yet: that is what the test is for.

## Services and actions

### Services: a request and a response

A **service** is a remote function call. A **service client** sends a **request** to a **service server**, and the server does some work and sends a **response** back. The client waits for the response, and the response goes only to the client that sent the request.

Click on the diagram below to expand it:

{% include figure popup=true image_path="/assets/images/tutorials/ros2_services_actions/service-request-response.svg" alt="Animated diagram of the /check_sensor service, of type std_srvs/srv/Trigger. Two service clients, the stress_test_client node and the ros2 service call command, are connected to the service, which is connected to the service server, the cpu_stress_test node. A request travels from stress_test_client to the server, and the response, 61.0 °C, travels back only to stress_test_client. A box lists the rules: the client sends a request and waits, the response goes back only to that client, there is one server per service name and any number of clients. The client is waiting, so the server must answer quickly, and a long job with progress and cancel is an action." caption="A service client sends a request, and only that client receives the response. The server must answer quickly, because the client is waiting." %}

Compare it with the topics of the publisher and subscriber tutorial:

- A topic is **one-way**: messages go from publishers to subscribers, and nothing comes back. A service is a **conversation**: every request has its response.
- A topic delivers every message to **every subscriber**. A service response goes back **only to the client that asked**.
- A topic can have any number of publishers. A service has **one server**, and any number of clients. ROS 2 doesn't prevent you from starting two servers with the same name, but the documentation is clear: "It is undefined which service server will receive client requests in the case of multiple service servers on the same service name."

The type of a service, defined in a `.srv` file, has two parts separated by `---`: the request and the response. We will use `std_srvs/srv/Trigger`, a standard type for "do something and tell me if it worked":

```bash
$ ros2 interface show std_srvs/srv/Trigger
---
bool success   # indicate successful run of triggered service
string message # informational, e.g. for error messages
```

The request is empty: the call itself is the command. The response says if it worked, with a message for humans.

You have already used services without knowing it. Every node offers a set of services to read and change its parameters, such as `/my_node/set_parameters`: that is how `ros2 param set` works. The transitions of a [lifecycle node](/tutorials/ros2/ros2-lifecycle-nodes/) are requested with the `change_state` service. A service is the right tool for anything that answers in a short time: read a value once, change a setting, enable a motor, start a recording.

### Actions: a goal, feedback and a result

Now imagine a request that takes time: "drive to the kitchen", "move the arm to this pose", "dock to the charger", "run a 30 s stress test". With a service, the client would wait for the whole time without knowing what is happening, and it could not change its mind. An **action** is made for these cases. An **action client** sends a **goal** to an **action server**, and then:

- The server can **accept or reject** the goal, and says so immediately.
- While it works, the server sends **feedback**: the distance to the kitchen, or the elapsed time and the CPU temperature of our stress test.
- The client can **cancel** the goal at any moment.
- When the work ends, the server sends the **result**, with the final state of the goal: **succeeded**, **canceled** or **aborted** (the server gave up because of an error).

The type of an action, defined in a `.action` file, has three parts: the goal, the result and the feedback. The best way to understand an action is to look at it working. Here is the sequence of messages in the test we are going to write, in the case where the client cancels it because the CPU is too hot:

{% include figure popup=true image_path="/assets/images/tutorials/ros2_services_actions/action-goal-feedback-result.svg" alt="Animated sequence diagram between the action client stress_test_client and the action server cpu_stress_test. The client sends the goal, duration 30 s, with the send_goal service request, and the server answers accepted. The client asks for the result with the get_result service request, whose answer comes at the end. With the CPU under load, the activity bar of the server turns red as it heats up, and the server publishes feedback on the feedback topic: 0 s, 57.6 °C; 1 s, 81.4 °C; 2 s, 91.5 °C. When the temperature goes above 90 °C, the client sends a cancel request with the cancel_goal service, and the server answers canceling. Finally the server answers the get_result request: CANCELED, max 91.5 °C. A box explains that an action is built on three services, send_goal, get_result and cancel_goal, and two topics, feedback and status, hidden under /stress_test/_action/." caption="The life of a goal: an action is built on three services and two topics." %}

The box at the bottom of the diagram reveals the secret of actions: **an action is not a new kind of communication**. It is a combination of three services and two topics, which ROS 2 creates for you under a hidden namespace:

| Under `/stress_test/_action/` | Kind    | What it carries                                         |
| :---------------------------- | :------ | :------------------------------------------------------ |
| `send_goal`                   | service | the goal, and the answer: accepted or rejected          |
| `cancel_goal`                 | service | the cancel request, and the answer                      |
| `get_result`                  | service | the request for the result, answered when the goal ends |
| `feedback`                    | topic   | the feedback messages                                   |
| `status`                      | topic   | the state of every goal of the server                   |

Like a service, an action has one server and any number of clients, and the ROS 2 documentation gives the same warning about two servers with the same name.

### Topic, service or action? When to use each

This is the core question of the tutorial, so here is everything side by side:

|                    | Topic                                       | Service                                              | Action                                                                                |
| :----------------- | :------------------------------------------ | :--------------------------------------------------- | :------------------------------------------------------------------------------------ |
| **Pattern**        | publish and subscribe                       | request and response                                 | goal, feedback and result                                                             |
| **Who receives**   | every subscriber                            | only the client that called                          | the client that sent the goal (feedback and status are topics that any node can read) |
| **Answer**         | none                                        | one response                                         | accepted or rejected, then feedback, then one result                                  |
| **Duration**       | continuous stream                           | short, milliseconds                                  | long, seconds or minutes                                                              |
| **Progress**       | no                                          | no                                                   | yes, with feedback                                                                    |
| **Cancel**         | no                                          | no                                                   | yes                                                                                   |
| **Endpoints**      | any number of each                          | one server, many clients                             | one server, many clients                                                              |
| **Interface file** | `.msg`                                      | `.srv`                                               | `.action`                                                                             |
| **Examples**       | sensor data, robot state, velocity commands | read or change a setting, enable a motor, parameters | navigate to a pose, move an arm, dock, stress test                                    |

To choose, ask these questions in order:

1. **Does the sender need an answer?** If not, and the data is a stream of values that anyone may want, use a **topic**. Sensor data, odometry, a velocity command at 20 Hz: none of them waits for a reply, and none of them should.
2. **Does the work take more than about a second, or might you want to stop it in the middle?** If yes, use an **action**. The ROS 2 documentation says it clearly: "Services should never be used for longer running processes, in particular processes that might need to be preempted for exceptional situations."
3. **Otherwise**, it's a short question with a short answer: use a **service**.

Two mistakes are worth a specific warning, because I see them often:

- **Polling a value with a service.** A node that calls a `get_temperature` service ten times per second is reinventing a topic, badly: each call costs a request and a response, and every other node that wants the value must poll too. If a value changes over time and more than one node may need it, publish it on a topic. A service is fine for reading a value **once**, for example at startup or before starting an operation, as our client does.
- **Building request and response with two topics.** A node that publishes a command on one topic and waits for the answer on another must match each answer with its request, and handle the case where no answer comes. It also gets confused when two clients ask at the same time. Services and actions do all of this for you.

## The example: a CPU stress test

Our server is a single node, `cpu_stress_test`, which offers both patterns. This is very common in real nodes: a camera driver, for example, publishes images on topics, offers services to change its settings, and sometimes actions for long operations.

- The **`check_sensor` service**, of type `std_srvs/srv/Trigger`, reads the CPU temperature once and answers immediately with the temperature and the number of CPU cores, or with an error if the sensor can't be read. It is a quick check, so it's a service.
- The **`stress_test` action**, of type `my_interfaces/action/StressTest`, keeps all the CPU cores busy for the duration requested in the goal, sends the elapsed time and the temperature as feedback once per second, and returns the maximum temperature as its result. It lasts many seconds, the user wants to see the progress, and it must be possible to stop it: it's an action.

The client, `stress_test_client`, does what a careful engineer would do by hand. First it calls the service, to check that the sensor works; then it sends the goal, prints the feedback, and **cancels the goal if the CPU goes above a maximum temperature**. Both the duration of the test and the maximum temperature are parameters of the client.

No standard action type fits a stress test, so we need our own. Custom interfaces will be the subject of a future tutorial of this series: here I keep the interface to the bare minimum.

## Defining the action interface

Interfaces can't be generated by an `ament_python` package, because the generator runs from CMake. The convention is to keep them in a dedicated package that contains only interfaces, and every package that uses them depends on it. Create it in the `src` folder of the workspace, then remove the package's own `include` and `src` folders, which an interface package doesn't need:

```bash
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_cmake --license Apache-2.0 my_interfaces
rm -r my_interfaces/include my_interfaces/src
mkdir my_interfaces/action
```

Create the file `~/ros2_ws/src/my_interfaces/action/StressTest.action`:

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

The three parts, separated by `---`, are always in this order: **goal**, **result** and **feedback**. Each part is a list of fields, like a message. The file name, in *CamelCase*, is the name of the type. Following the ROS conventions, durations are in seconds and temperatures in degrees Celsius, and the comments say so.

Then tell CMake to generate the code of the interface. In `~/ros2_ws/src/my_interfaces/CMakeLists.txt`, replace the commented lines under `find_package(ament_cmake REQUIRED)` with these:

```cmake
find_package(rosidl_default_generators REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "action/StressTest.action"
)
```

`rosidl_generate_interfaces()` generates the C++ headers and the Python module of every interface in the list. In `~/ros2_ws/src/my_interfaces/package.xml`, add the generator and the runtime dependency after the `buildtool_depend` line, and declare that the package contains interfaces before the `<export>` tag:

```xml
  <buildtool_depend>ament_cmake</buildtool_depend>
  <buildtool_depend>rosidl_default_generators</buildtool_depend>

  <exec_depend>rosidl_default_runtime</exec_depend>

  <test_depend>ament_lint_auto</test_depend>
  <test_depend>ament_lint_common</test_depend>

  <member_of_group>rosidl_interface_packages</member_of_group>
```

The order of the tags matters: `<member_of_group>` must come after the `<test_depend>` tags, or the `xmllint` test of the package fails. Build the package and source the workspace:

```bash
cd ~/ros2_ws
colcon build --packages-select my_interfaces
source install/setup.bash
```

`ros2 interface show` confirms that ROS 2 knows the new type: it prints the content of `StressTest.action`, comments included.

```bash
ros2 interface show my_interfaces/action/StressTest
```

## Writing the nodes in C++

The C++ nodes go into the `my_cpp_pkg` package: a server, with the service and the action, and a client.

### The C++ service and action server

Create the file `~/ros2_ws/src/my_cpp_pkg/src/cpu_stress_test.cpp`:

```cpp
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <memory>
#include <optional>
#include <string>
#include <thread>
#include <vector>

#include "my_interfaces/action/stress_test.hpp"
#include "rclcpp/rclcpp.hpp"
#include "rclcpp_action/rclcpp_action.hpp"
#include "std_srvs/srv/trigger.hpp"

using StressTest = my_interfaces::action::StressTest;
using GoalHandleStressTest = rclcpp_action::ServerGoalHandle<StressTest>;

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

class CpuStressTest : public rclcpp::Node
{
public:
  CpuStressTest()
  : Node("cpu_stress_test"), _temperature_file(find_cpu_temperature_file()),
    _cores(std::max(1u, std::thread::hardware_concurrency()))
  {
    _check_service = create_service<std_srvs::srv::Trigger>(
      "check_sensor",
      [this](const std::shared_ptr<std_srvs::srv::Trigger::Request>,
      std::shared_ptr<std_srvs::srv::Trigger::Response> response) {
        check_sensor(*response);
      });

    _action_server = rclcpp_action::create_server<StressTest>(
      this, "stress_test",
      [this](const rclcpp_action::GoalUUID &, std::shared_ptr<const StressTest::Goal> goal) {
        return handle_goal(*goal);
      },
      [this](const std::shared_ptr<GoalHandleStressTest>) {
        return handle_cancel();
      },
      [this](const std::shared_ptr<GoalHandleStressTest> goal_handle) {
        handle_accepted(goal_handle);
      });

    RCLCPP_INFO(get_logger(), "Ready: %u CPU cores", _cores);
  }

  ~CpuStressTest() override
  {
    if (_test_thread.joinable()) {
      _test_thread.join();
    }
  }

private:
  // Returns the CPU temperature in degrees Celsius, if it can be read
  std::optional<double> read_cpu_temperature() const
  {
    // The file contains the temperature in millidegrees Celsius, for example "45875"
    std::ifstream file(_temperature_file);
    long millidegrees = 0;
    if (_temperature_file.empty() || !(file >> millidegrees)) {
      return std::nullopt;
    }
    return millidegrees / 1000.0;
  }

  // ---------- Service ----------

  void check_sensor(std_srvs::srv::Trigger::Response & response)
  {
    const auto temperature = read_cpu_temperature();
    response.success = temperature.has_value();
    if (response.success) {
      char text[64];
      std::snprintf(text, sizeof(text), "%.1f °C, %u CPU cores", *temperature, _cores);
      response.message = text;
    } else {
      response.message = "Cannot read the CPU temperature";
    }
    RCLCPP_INFO(get_logger(), "check_sensor: %s", response.message.c_str());
  }

  // ---------- Action ----------

  rclcpp_action::GoalResponse handle_goal(const StressTest::Goal & goal)
  {
    if (goal.duration <= 0.0 || goal.duration > _max_duration) {
      RCLCPP_WARN(
        get_logger(), "Goal rejected: the duration must be between 0 and %.0f s",
        _max_duration);
      return rclcpp_action::GoalResponse::REJECT;
    }
    if (!read_cpu_temperature()) {
      RCLCPP_WARN(get_logger(), "Goal rejected: cannot read the CPU temperature");
      return rclcpp_action::GoalResponse::REJECT;
    }
    if (_test_running.exchange(true)) {
      RCLCPP_WARN(get_logger(), "Goal rejected: a test is already running");
      return rclcpp_action::GoalResponse::REJECT;
    }
    RCLCPP_INFO(get_logger(), "Goal accepted: %.0f s stress test", goal.duration);
    return rclcpp_action::GoalResponse::ACCEPT_AND_EXECUTE;
  }

  rclcpp_action::CancelResponse handle_cancel()
  {
    RCLCPP_INFO(get_logger(), "Cancel request received");
    return rclcpp_action::CancelResponse::ACCEPT;
  }

  void handle_accepted(const std::shared_ptr<GoalHandleStressTest> goal_handle)
  {
    // The test lasts for many seconds: run it in its own thread,
    // so that the executor stays free to process other requests
    if (_test_thread.joinable()) {
      _test_thread.join();  // the previous test is over: release its thread
    }
    _test_thread = std::thread([this, goal_handle]() {execute(goal_handle);});
  }

  void execute(const std::shared_ptr<GoalHandleStressTest> goal_handle)
  {
    const double duration = goal_handle->get_goal()->duration;
    auto feedback = std::make_shared<StressTest::Feedback>();
    auto result = std::make_shared<StressTest::Result>();

    start_load();
    const auto start = std::chrono::steady_clock::now();
    rclcpp::WallRate loop_rate(1.0);  // 1 Hz: one feedback message per second

    while (rclcpp::ok()) {
      const std::chrono::duration<double> elapsed = std::chrono::steady_clock::now() - start;
      result->elapsed = elapsed.count();

      if (goal_handle->is_canceling()) {
        stop_load();
        goal_handle->canceled(result);
        RCLCPP_INFO(get_logger(), "Test canceled after %.0f s", result->elapsed);
        break;
      }

      const auto temperature = read_cpu_temperature();
      if (!temperature) {
        stop_load();
        goal_handle->abort(result);
        RCLCPP_ERROR(get_logger(), "Test aborted: cannot read the CPU temperature");
        break;
      }
      result->max_temperature = std::max(result->max_temperature, *temperature);

      if (result->elapsed >= duration) {
        stop_load();
        goal_handle->succeed(result);
        RCLCPP_INFO(
          get_logger(), "Test completed: max temperature %.1f °C", result->max_temperature);
        break;
      }

      feedback->temperature = *temperature;
      feedback->elapsed = result->elapsed;
      goal_handle->publish_feedback(feedback);

      loop_rate.sleep();
    }

    if (!rclcpp::ok()) {
      // Ctrl+C during the test: the goal must still end, but the result can't be sent anymore
      stop_load();
      try {
        goal_handle->abort(result);
      } catch (const std::runtime_error &) {
      }
    }
  }

  // Starts one thread per CPU core, each one doing math until stop_load() is called
  void start_load()
  {
    _stop_load = false;
    for (unsigned int i = 0; i < _cores; ++i) {
      _workers.emplace_back(
        [this]() {
          // Four independent values: the core computes them in parallel, and gets hotter
          double x[4] = {1.0, 2.0, 3.0, 4.0};
          while (!_stop_load) {
            for (int j = 0; j < 1000000; ++j) {
              for (auto & value : x) {
                value = std::sqrt(value * value + 1.0);
              }
            }
          }
          volatile double sink = x[0] + x[1] + x[2] + x[3];  // the compiler keeps the math
          (void)sink;
        });
    }
  }

  // Stops the load threads, and allows a new test to start
  void stop_load()
  {
    _stop_load = true;
    for (auto & worker : _workers) {
      worker.join();
    }
    _workers.clear();
    _test_running = false;
  }

  std::filesystem::path _temperature_file;
  const unsigned int _cores;
  const double _max_duration = 600.0;  // seconds

  rclcpp::Service<std_srvs::srv::Trigger>::SharedPtr _check_service;
  rclcpp_action::Server<StressTest>::SharedPtr _action_server;

  std::atomic<bool> _test_running{false};
  std::thread _test_thread;
  std::atomic<bool> _stop_load{false};
  std::vector<std::thread> _workers;
};

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<CpuStressTest>());
  rclcpp::shutdown();
  return 0;
}
```

It's longer than the temperature nodes, so let's go through it in parts. `read_word()` and `find_cpu_temperature_file()` come unchanged from the publisher and subscriber tutorial. `read_cpu_temperature()` returns the temperature in a `std::optional`, which is empty when the sensor can't be read.

**The interface headers.** As for messages, the header file name is the type name in *snake_case*: `StressTest` in the `my_interfaces` package becomes `my_interfaces/action/stress_test.hpp`, and the C++ type is `my_interfaces::action::StressTest`. It contains three nested types, `StressTest::Goal`, `StressTest::Result` and `StressTest::Feedback`. The same applies to services: `std_srvs/srv/trigger.hpp` defines `std_srvs::srv::Trigger`, with `Trigger::Request` and `Trigger::Response`. The `using` declarations at the top only make the names shorter.

**The service** is created with `create_service<std_srvs::srv::Trigger>("check_sensor", callback)`. Like a subscription, it's stored in a member, and its name is relative, so it follows the namespace of the node. The callback receives the request and the response: the request of `Trigger` is empty, so the lambda doesn't even give it a name, and `check_sensor()` only fills the response. When the callback returns, `rclcpp` sends the response to the client. Keep service callbacks short: `rclcpp::spin()` uses a single-threaded executor, which can't do anything else while a callback runs, and meanwhile the client is waiting.

**The action server** is created with `rclcpp_action::create_server<StressTest>()`, which needs the node, the name of the action, and **three callbacks** that decide the fate of each goal:

- **`handle_goal()`** is called when a goal arrives, and must decide immediately: `ACCEPT_AND_EXECUTE` or `REJECT`. It's the place to validate the goal. Our server rejects a duration that is negative, zero or longer than 10 minutes, rejects every goal when the temperature can't be read, and rejects a goal while another test is running, because two stress tests at the same time make no sense. `_test_running.exchange(true)` sets the flag and returns its previous value in a single atomic operation, so two goals can never both find it `false`. The first parameter of the callback is the **goal ID**, a unique identifier that the client generates for each goal; we don't need it here.
- **`handle_cancel()`** is called when a client asks to cancel a goal, and can accept or reject the request. Accepting a cancel request doesn't stop anything by itself: it only marks the goal as *canceling*. Stopping the work is up to the code that executes the goal.
- **`handle_accepted()`** is called after a goal has been accepted, and must **return quickly** too. The test lasts many seconds, so this callback starts a thread that runs `execute()`, and returns. If it ran the test itself, the executor would be blocked for the whole test: the node couldn't answer the `check_sensor` service, or even receive the cancel request of the test it is running.

**`execute()`** is the heart of the action. It starts the load, then loops once per second, with an `rclcpp::WallRate`, until one of these happens:

- The client has asked to cancel: `goal_handle->is_canceling()` becomes `true`. The loop stops the load and ends the goal with `goal_handle->canceled(result)`.
- The temperature can't be read anymore: the server can't do its job, so it ends the goal with `goal_handle->abort(result)`.
- The requested duration has passed: `goal_handle->succeed(result)`.
- Otherwise, the loop sends the feedback with `goal_handle->publish_feedback(feedback)`.

Every accepted goal must end in exactly one of the three final states, and each of them sends the result to the client. Here the result is useful in all three cases: even a canceled test tells you the maximum temperature it reached.

**The end of the loop, when ROS 2 shuts down.** If you press `Ctrl+C` while a test is running, `rclcpp::ok()` becomes `false` and the loop ends without a final state. The load must stop anyway, and the goal still needs a final state. A goal handle destroyed without one tries to end the goal and send the result, which fails with an exception once ROS 2 is shut down. On Jazzy, this exception is thrown in a destructor and kills the node with two messages: `terminate called after throwing an instance of 'std::runtime_error'` and `Asked to publish result for goal that does not exist`. Lyrical catches the exception in the destructor. Calling `abort()` sets the final state explicitly, and works on both. It still can't send the result, so we ignore the exception it throws.

**The load** is plain C++. `start_load()` starts one thread per CPU core, and each thread computes square roots until `_stop_load` becomes `true`. The core can compute the four independent values in parallel, so four values keep it busier than one would, and the CPU gets hotter. `stop_load()` sets the flag, waits for the threads to end, and clears `_test_running`, so that a new test can start. `stop_load()` is called **before** the final state is set, so the client that receives the result can immediately start a new test.

**The test thread**, `_test_thread`, is a member of the class: it is joined before a new test starts, and in the destructor. Many examples detach the thread instead, but a detached thread may still be running when the node is destroyed, and access members that don't exist anymore.

### The C++ service and action client

Create the file `~/ros2_ws/src/my_cpp_pkg/src/stress_test_client.cpp`:

```cpp
#include <chrono>
#include <memory>

#include "my_interfaces/action/stress_test.hpp"
#include "rclcpp/rclcpp.hpp"
#include "rclcpp_action/rclcpp_action.hpp"
#include "std_srvs/srv/trigger.hpp"

using namespace std::chrono_literals;
using StressTest = my_interfaces::action::StressTest;
using GoalHandleStressTest = rclcpp_action::ClientGoalHandle<StressTest>;

class StressTestClient : public rclcpp::Node
{
public:
  StressTestClient()
  : Node("stress_test_client")
  {
    _duration = declare_parameter("duration", 30.0);
    _max_temperature = declare_parameter("max_temperature", 90.0);

    _check_client = create_client<std_srvs::srv::Trigger>("check_sensor");
    _action_client = rclcpp_action::create_client<StressTest>(this, "stress_test");
  }

  // Checks the sensor with the service, then runs the test with the action
  void run()
  {
    if (check_sensor()) {
      run_stress_test();
    }
  }

private:
  // ---------- Service client ----------

  bool check_sensor()
  {
    if (!_check_client->wait_for_service(5s)) {
      RCLCPP_ERROR(get_logger(), "The check_sensor service is not available");
      return false;
    }

    auto request = std::make_shared<std_srvs::srv::Trigger::Request>();
    auto future = _check_client->async_send_request(request);
    if (rclcpp::spin_until_future_complete(shared_from_this(), future, 5s) !=
      rclcpp::FutureReturnCode::SUCCESS)
    {
      RCLCPP_ERROR(get_logger(), "No response from the check_sensor service");
      return false;
    }

    const auto response = future.get();
    if (!response->success) {
      RCLCPP_ERROR(get_logger(), "Sensor check failed: %s", response->message.c_str());
      return false;
    }
    RCLCPP_INFO(get_logger(), "Sensor check passed: %s", response->message.c_str());
    return true;
  }

  // ---------- Action client ----------

  void run_stress_test()
  {
    if (!_action_client->wait_for_action_server(5s)) {
      RCLCPP_ERROR(get_logger(), "The stress_test action server is not available");
      return;
    }

    StressTest::Goal goal;
    goal.duration = _duration;

    rclcpp_action::Client<StressTest>::SendGoalOptions options;
    options.feedback_callback =
      [this](GoalHandleStressTest::SharedPtr goal_handle,
      const std::shared_ptr<const StressTest::Feedback> feedback) {
        feedback_callback(goal_handle, *feedback);
      };

    RCLCPP_INFO(get_logger(), "Sending the goal: %.0f s stress test", goal.duration);
    auto goal_future = _action_client->async_send_goal(goal, options);
    if (rclcpp::spin_until_future_complete(shared_from_this(), goal_future) !=
      rclcpp::FutureReturnCode::SUCCESS)
    {
      return;
    }
    const auto goal_handle = goal_future.get();
    if (!goal_handle) {
      RCLCPP_ERROR(get_logger(), "Goal rejected by the server");
      return;
    }
    RCLCPP_INFO(get_logger(), "Goal accepted");

    auto result_future = _action_client->async_get_result(goal_handle);
    if (rclcpp::spin_until_future_complete(shared_from_this(), result_future) !=
      rclcpp::FutureReturnCode::SUCCESS)
    {
      return;
    }

    const auto wrapped_result = result_future.get();
    const auto & result = *wrapped_result.result;
    switch (wrapped_result.code) {
      case rclcpp_action::ResultCode::SUCCEEDED:
        RCLCPP_INFO(
          get_logger(), "Test completed in %.0f s: max temperature %.1f °C",
          result.elapsed, result.max_temperature);
        break;
      case rclcpp_action::ResultCode::CANCELED:
        RCLCPP_WARN(
          get_logger(), "Test canceled after %.0f s: max temperature %.1f °C",
          result.elapsed, result.max_temperature);
        break;
      default:
        RCLCPP_ERROR(get_logger(), "Test aborted by the server");
        break;
    }
  }

  void feedback_callback(
    const GoalHandleStressTest::SharedPtr goal_handle, const StressTest::Feedback & feedback)
  {
    RCLCPP_INFO(get_logger(), "%3.0f s: %.1f °C", feedback.elapsed, feedback.temperature);
    if (feedback.temperature > _max_temperature && !_cancel_requested) {
      RCLCPP_WARN(get_logger(), "Above %.1f °C: canceling the test", _max_temperature);
      _action_client->async_cancel_goal(goal_handle);
      _cancel_requested = true;
    }
  }

  double _duration;
  double _max_temperature;
  bool _cancel_requested = false;

  rclcpp::Client<std_srvs::srv::Trigger>::SharedPtr _check_client;
  rclcpp_action::Client<StressTest>::SharedPtr _action_client;
};

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<StressTestClient>();
  node->run();
  rclcpp::shutdown();
  return 0;
}
```

This node is different from all the nodes we have written so far: it's not a node that runs forever, but a node that **does a job and exits**, like a script. That's why `main()` calls `run()` instead of `spin()`: it checks the sensor and runs the test.

**The parameters**, `duration` and `max_temperature`, are declared in the constructor with their default values, 30 s and 90 °C, and read once.

**The service client** is created with `create_client<std_srvs::srv::Trigger>("check_sensor")`. Calling the service takes three steps:

1. **`wait_for_service(5s)`** waits until a server is available, for at most 5 seconds. Never skip this step: a request sent before the server is discovered is lost, and the client waits for a response that never comes.
2. **`async_send_request(request)`** sends the request and returns immediately with a **future**, an object that will contain the response when it arrives. In C++ there is no blocking call: every service call is asynchronous.
3. **`rclcpp::spin_until_future_complete(shared_from_this(), future, 5s)`** spins the node until the future is complete, or until the timeout expires. The response, like a message, is received by the executor, so somebody must spin the node: here it's this function, which returns `SUCCESS` when the response has arrived. `future.get()` then returns the response.

**The action client** is created with `rclcpp_action::create_client<StressTest>(this, "stress_test")`, and `run_stress_test()` follows the life of the goal:

1. **`wait_for_action_server(5s)`** waits for the server, for the same reason as `wait_for_service()`.
2. **`async_send_goal(goal, options)`** sends the goal. `SendGoalOptions` holds the optional callbacks of the goal: here only `feedback_callback`, which is called for every feedback message. There are also `goal_response_callback` and `result_callback`, which we don't need because we wait for the futures instead.
3. The future returned by `async_send_goal()` contains the **goal handle** when the server has answered. If the server rejected the goal, the goal handle is a null pointer.
4. **`async_get_result(goal_handle)`** asks for the result, which arrives when the goal ends. While we wait for it, `spin_until_future_complete()` also runs the feedback callback, once per second.
5. The result is a **`WrappedResult`**: `code` is the final state of the goal (`SUCCEEDED`, `CANCELED` or `ABORTED`), and `result` is the `StressTest::Result` message filled by the server.

**`feedback_callback()`** prints the feedback, and when the temperature goes above `max_temperature`, it cancels the goal with `async_cancel_goal(goal_handle)`. The `_cancel_requested` flag avoids sending a new cancel request for every following feedback message. The server stops the load and ends the goal as canceled, and the result tells us the maximum temperature reached.

> :warning: **Warning**: `spin_until_future_complete()` works here because the client node is not spinning anywhere else. **Never call it from a callback** of a node that is spinning, for example to call a service from a timer callback: it throws a `std::runtime_error`. I explain why, and what to do instead, in the troubleshooting section.

### Building the C++ nodes

The code uses three more packages: `rclcpp_action`, `std_srvs` and our `my_interfaces`. Add them to `~/ros2_ws/src/my_cpp_pkg/package.xml`, after the existing dependencies:

```xml
  <depend>rclcpp</depend>
  <depend>std_msgs</depend>
  <depend>rclcpp_action</depend>
  <depend>std_srvs</depend>
  <depend>my_interfaces</depend>
```

The `<depend>` on `my_interfaces` is also what makes colcon build it before `my_cpp_pkg`. Then add these lines to `~/ros2_ws/src/my_cpp_pkg/CMakeLists.txt`, before the `if(BUILD_TESTING)` block. If you followed the publisher and subscriber tutorial, `CMakeLists.txt` already has an `install(TARGETS ...)` command for the temperature nodes: the `install()` command below adds the new executables.

```cmake
find_package(rclcpp_action REQUIRED)
find_package(std_srvs REQUIRED)
find_package(my_interfaces REQUIRED)

add_executable(cpu_stress_test src/cpu_stress_test.cpp)
target_link_libraries(cpu_stress_test
  ${rclcpp_TARGETS} ${rclcpp_action_TARGETS} ${std_srvs_TARGETS} ${my_interfaces_TARGETS})

add_executable(stress_test_client src/stress_test_client.cpp)
target_link_libraries(stress_test_client
  ${rclcpp_TARGETS} ${rclcpp_action_TARGETS} ${std_srvs_TARGETS} ${my_interfaces_TARGETS})

install(TARGETS
  cpu_stress_test
  stress_test_client
  DESTINATION lib/${PROJECT_NAME})
```

Build the two packages. colcon builds `my_interfaces` first, because `my_cpp_pkg` depends on it:

```bash
cd ~/ros2_ws
colcon build --symlink-install --packages-select my_interfaces my_cpp_pkg
```

### Running the C++ nodes

Open a new terminal, source the workspace, and start the server:

```bash
source ~/ros2_ws/install/setup.bash
ros2 run my_cpp_pkg cpu_stress_test
```

```bash
[INFO] [1797107994.282096729] [cpu_stress_test]: Ready: 12 CPU cores
```

In a second terminal, start the client with its default parameters, a 30 s test and a maximum of 90 °C:

```bash
source ~/ros2_ws/install/setup.bash
ros2 run my_cpp_pkg stress_test_client
```

```bash
[INFO] [1797108051.255949531] [stress_test_client]: Sensor check passed: 57.8 °C, 12 CPU cores
[INFO] [1797108051.256115192] [stress_test_client]: Sending the goal: 30 s stress test
[INFO] [1797108051.256595064] [stress_test_client]: Goal accepted
[INFO] [1797108051.264674463] [stress_test_client]:   0 s: 57.6 °C
[INFO] [1797108052.259973323] [stress_test_client]:   1 s: 81.4 °C
[INFO] [1797108053.257361385] [stress_test_client]:   2 s: 91.5 °C
[WARN] [1797108053.257420749] [stress_test_client]: Above 90.0 °C: canceling the test
[WARN] [1797108054.275652211] [stress_test_client]: Test canceled after 3 s: max temperature 91.5 °C
```

The test lasted 3 seconds instead of 30, and that's not a bug: it's the client doing its job. I ran it on my laptop, whose AMD Ryzen CPU goes from 58 °C to over 90 °C in two seconds of full load. The client canceled the goal, and the server stopped the load and answered with the result. On a desktop PC with a good cooler, the test runs to the end.

The server shows the same story from its side:

```bash
[INFO] [1797108051.185737111] [cpu_stress_test]: check_sensor: 57.8 °C, 12 CPU cores
[INFO] [1797108051.256377582] [cpu_stress_test]: Goal accepted: 30 s stress test
[INFO] [1797108053.257618537] [cpu_stress_test]: Cancel request received
[INFO] [1797108054.275307340] [cpu_stress_test]: Test canceled after 3 s
```

Notice that one second passes between `Cancel request received` and `Test canceled`: the server checks for a cancel request once per loop, so the load stops at the next iteration. A real action server should check often enough that a cancel request is honored quickly.

Now let me see how far my laptop goes. I let the CPU cool down, then run a 10 s test with a higher limit, setting the parameters from the command line:

```bash
ros2 run my_cpp_pkg stress_test_client --ros-args -p duration:=10.0 -p max_temperature:=105.0
```

```bash
[INFO] [1797108109.140435334] [stress_test_client]: Sensor check passed: 63.8 °C, 12 CPU cores
[INFO] [1797108109.140564958] [stress_test_client]: Sending the goal: 10 s stress test
[INFO] [1797108109.140865061] [stress_test_client]: Goal accepted
[INFO] [1797108109.148674387] [stress_test_client]:   0 s: 63.8 °C
[INFO] [1797108110.142926262] [stress_test_client]:   1 s: 84.0 °C
[INFO] [1797108111.141649798] [stress_test_client]:   2 s: 93.1 °C
[INFO] [1797108112.141628014] [stress_test_client]:   3 s: 96.9 °C
[INFO] [1797108113.141767980] [stress_test_client]:   4 s: 98.8 °C
[INFO] [1797108114.142778015] [stress_test_client]:   5 s: 99.5 °C
[INFO] [1797108115.141687814] [stress_test_client]:   6 s: 99.9 °C
[INFO] [1797108116.141690474] [stress_test_client]:   7 s: 100.0 °C
[INFO] [1797108117.141668060] [stress_test_client]:   8 s: 100.1 °C
[INFO] [1797108118.141698655] [stress_test_client]:   9 s: 100.2 °C
[INFO] [1797108119.158965123] [stress_test_client]: Test completed in 10 s: max temperature 100.4 °C
```

The goal succeeded, and the feedback tells an interesting story: the temperature climbs fast and stops at about 100 °C. That's the temperature limit of this CPU: there, it stops raising its frequency, and lowers it if needed, to stay within the limit. In other words, this laptop can't hold its maximum all-core speed for more than a few seconds. If it were the computer of a robot, a heavy perception pipeline would run slower after a few seconds than in a short test on the bench. The node measures only the temperature: to see the frequency drop, watch it during the test with `watch -n1 "grep MHz /proc/cpuinfo"` on a PC, or `tegrastats` on a Jetson. This is exactly what a stress test is for, and why you should run one on every new robot computer, inside its real enclosure.

> :pushpin: **Note**: the client is a node like the others, so it reaches the server on any machine of the same ROS 2 network. Run the server on the robot and the client on your laptop, and you test the robot computer from your desk. If they don't see each other, [ROS 2 on Multiple Machines](/tutorials/ros2/ros2-multi-machine-networking/) explains why.

## Writing the nodes in Python

The Python nodes go into the `my_py_pkg` package. They do exactly the same as the C++ ones, so I only explain the differences. The server has a few important ones.

### The Python service and action server

Create the file `~/ros2_ws/src/my_py_pkg/my_py_pkg/cpu_stress_test.py`:

```python
import math
import multiprocessing
import os
from pathlib import Path
import threading
import time

from my_interfaces.action import StressTest
import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node
from std_srvs.srv import Trigger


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


def burn_cpu():
    """Keep one CPU core busy doing math, until the process is terminated."""
    x = 1.0
    try:
        while True:
            x = math.sqrt(x * x + 1.0)
    except KeyboardInterrupt:
        pass


class CpuStressTest(Node):

    def __init__(self):
        super().__init__('cpu_stress_test')
        self._temperature_file = find_cpu_temperature_file()
        self._cores = os.cpu_count() or 1
        self._max_duration = 600.0  # seconds
        self._test_running = False
        self._lock = threading.Lock()
        self._workers = []

        # Reentrant: the callbacks can run in parallel, so the node can accept
        # a cancel request or a service call while a test is running
        callback_group = ReentrantCallbackGroup()

        self._check_service = self.create_service(
            Trigger, 'check_sensor', self.check_sensor_callback,
            callback_group=callback_group)

        self._action_server = ActionServer(
            self, StressTest, 'stress_test',
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback,
            callback_group=callback_group)

        self.get_logger().info(f'Ready: {self._cores} CPU cores')

    def read_cpu_temperature(self):
        """Return the CPU temperature in degrees Celsius, or None if it cannot be read."""
        if self._temperature_file is None:
            return None
        try:
            # The file contains the temperature in millidegrees Celsius, for example "45875"
            return int(self._temperature_file.read_text()) / 1000.0
        except (OSError, ValueError):
            return None

    # ---------- Service ----------

    def check_sensor_callback(self, request, response):
        temperature = self.read_cpu_temperature()
        response.success = temperature is not None
        if response.success:
            response.message = f'{temperature:.1f} °C, {self._cores} CPU cores'
        else:
            response.message = 'Cannot read the CPU temperature'
        self.get_logger().info(f'check_sensor: {response.message}')
        return response

    # ---------- Action ----------

    def goal_callback(self, goal):
        if goal.duration <= 0.0 or goal.duration > self._max_duration:
            self.get_logger().warning(
                'Goal rejected: the duration must be between 0 and '
                f'{self._max_duration:.0f} s')
            return GoalResponse.REJECT
        if self.read_cpu_temperature() is None:
            self.get_logger().warning('Goal rejected: cannot read the CPU temperature')
            return GoalResponse.REJECT
        with self._lock:
            if self._test_running:
                self.get_logger().warning('Goal rejected: a test is already running')
                return GoalResponse.REJECT
            self._test_running = True
        self.get_logger().info(f'Goal accepted: {goal.duration:.0f} s stress test')
        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        self.get_logger().info('Cancel request received')
        return CancelResponse.ACCEPT

    def execute_callback(self, goal_handle):
        duration = goal_handle.request.duration
        feedback = StressTest.Feedback()
        result = StressTest.Result()

        self.start_load()
        start = time.monotonic()
        while rclpy.ok():
            result.elapsed = time.monotonic() - start

            if goal_handle.is_cancel_requested:
                self.stop_load()
                goal_handle.canceled()
                self.get_logger().info(f'Test canceled after {result.elapsed:.0f} s')
                return result

            temperature = self.read_cpu_temperature()
            if temperature is None:
                self.stop_load()
                goal_handle.abort()
                self.get_logger().error('Test aborted: cannot read the CPU temperature')
                return result
            result.max_temperature = max(result.max_temperature, temperature)

            if result.elapsed >= duration:
                self.stop_load()
                goal_handle.succeed()
                self.get_logger().info(
                    f'Test completed: max temperature {result.max_temperature:.1f} °C')
                return result

            feedback.temperature = temperature
            feedback.elapsed = result.elapsed
            goal_handle.publish_feedback(feedback)

            time.sleep(1.0)  # one feedback message per second

        self.stop_load()  # Ctrl+C: ROS 2 is shutting down
        return result

    def start_load(self):
        """Start one process per CPU core, each one doing math until stop_load() is called."""
        # Processes, not threads: because of the Python GIL, threads would use only one core
        context = multiprocessing.get_context('spawn')
        self._workers = [
            context.Process(target=burn_cpu, daemon=True) for _ in range(self._cores)]
        for worker in self._workers:
            worker.start()

    def stop_load(self):
        """Stop the load processes, and allow a new test to start."""
        for worker in self._workers:
            worker.terminate()
        for worker in self._workers:
            worker.join()
        self._workers = []
        with self._lock:
            self._test_running = False


def main(args=None):
    rclpy.init(args=args)
    node = CpuStressTest()
    executor = MultiThreadedExecutor()
    try:
        rclpy.spin(node, executor=executor)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
```

The differences from the C++ version:

- **The interfaces are imported** from the `action` and `srv` modules of their packages: `from my_interfaces.action import StressTest` and `from std_srvs.srv import Trigger`.
- **The service callback** receives the request and the response, fills the response and **returns it**.
- **`ActionServer()`** takes the callbacks as keyword arguments. `goal_callback` and `cancel_callback` play the same roles as in C++: the first returns `GoalResponse.ACCEPT` or `REJECT`, the second `CancelResponse.ACCEPT` or `REJECT`. `rclpy` also has a `handle_accepted_callback` argument, the equivalent of `handle_accepted()`, but we don't need it: by default, `rclpy` calls `execute_callback` for every accepted goal.
- **`execute_callback()`** ends the goal with `goal_handle.succeed()`, `canceled()` or `abort()`, and **returns the result**. If it returns without setting a final state, `rclpy` logs a warning and aborts the goal.
- **The `_test_running` flag** is protected by a `threading.Lock`, because, as we are about to see, the callbacks of this node can run in parallel.

**The executor and the callback group.** `execute_callback()` runs for the whole test, and it runs in the executor, like every callback. The default single-threaded executor would stay busy for the whole test, which is exactly what `handle_accepted()` avoids in C++: no answer to `check_sensor`, and no processing of the cancel request, so the client couldn't stop the test. That's why `main()` spins the node with a **`MultiThreadedExecutor`**, which runs callbacks in parallel threads. `rclpy` runs `execute_callback()` as a separate task, outside any callback group, so the executor alone keeps the node responsive during a test. I also put the service and the action server in a **`ReentrantCallbackGroup`**: a callback group decides which callbacks are allowed to run at the same time, and *reentrant* means "all of them", so even a slow service callback couldn't hold back the action server. The C++ server solves the same problem in another way, by running the test in its own thread. Executors and callback groups have a tutorial of their own, [ROS 2 Executors and Callback Groups](/tutorials/ros2/ros2-executors-callback-groups/); for now, remember the rule: **a callback that blocks the executor blocks the whole node**.

**The load uses processes, not threads.** In Python, the GIL (Global Interpreter Lock) lets only one thread at a time run Python code, so one thread per core, twelve on my laptop, would keep only one core busy. `multiprocessing` starts one separate Python process per core instead. The `spawn` method starts each process from scratch, which is the safe choice in a program that already runs threads, like a ROS 2 node. The processes are `daemon` processes, so they are terminated when the node exits normally. If the node is killed with `kill -9` or crashes, they keep running, and you must stop them by hand. Their command line doesn't contain the name of the node, so list them first with `pgrep -af spawn_main`, then stop them with `pkill -f spawn_main`. Check the list before: this command matches every Python process started with the `spawn` method, including those of other programs. Finally, `burn_cpu()` catches `KeyboardInterrupt`, because `Ctrl+C` in the terminal reaches every process, not only the node: without this catch, each process would print a traceback.

> :pushpin: **Note**: if you stop the Python server with `Ctrl+C` while a test is running, `rclpy` logs a warning, `Goal state not set, assuming aborted`, and a couple of errors, because the goal can't end properly once ROS 2 has shut down. They are harmless: the load processes are stopped, and the node exits.

### The Python service and action client

Create the file `~/ros2_ws/src/my_py_pkg/my_py_pkg/stress_test_client.py`:

```python
from action_msgs.msg import GoalStatus
from my_interfaces.action import StressTest
import rclpy
from rclpy.action import ActionClient
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_srvs.srv import Trigger


class StressTestClient(Node):

    def __init__(self):
        super().__init__('stress_test_client')
        self._duration = self.declare_parameter('duration', 30.0).value
        self._max_temperature = self.declare_parameter('max_temperature', 90.0).value
        self._goal_handle = None
        self._cancel_requested = False

        self._check_client = self.create_client(Trigger, 'check_sensor')
        self._action_client = ActionClient(self, StressTest, 'stress_test')

    def run(self):
        """Check the sensor with the service, then run the test with the action."""
        if self.check_sensor():
            self.run_stress_test()

    # ---------- Service client ----------

    def check_sensor(self):
        if not self._check_client.wait_for_service(timeout_sec=5.0):
            self.get_logger().error('The check_sensor service is not available')
            return False

        future = self._check_client.call_async(Trigger.Request())
        rclpy.spin_until_future_complete(self, future, timeout_sec=5.0)
        response = future.result()
        if response is None:
            self.get_logger().error('No response from the check_sensor service')
            return False

        if not response.success:
            self.get_logger().error(f'Sensor check failed: {response.message}')
            return False
        self.get_logger().info(f'Sensor check passed: {response.message}')
        return True

    # ---------- Action client ----------

    def run_stress_test(self):
        if not self._action_client.wait_for_server(timeout_sec=5.0):
            self.get_logger().error('The stress_test action server is not available')
            return

        goal = StressTest.Goal()
        goal.duration = self._duration

        self.get_logger().info(f'Sending the goal: {goal.duration:.0f} s stress test')
        goal_future = self._action_client.send_goal_async(
            goal, feedback_callback=self.feedback_callback)
        rclpy.spin_until_future_complete(self, goal_future)
        self._goal_handle = goal_future.result()
        if not self._goal_handle.accepted:
            self.get_logger().error('Goal rejected by the server')
            return
        self.get_logger().info('Goal accepted')

        result_future = self._goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        status = result_future.result().status
        result = result_future.result().result

        if status == GoalStatus.STATUS_SUCCEEDED:
            self.get_logger().info(
                f'Test completed in {result.elapsed:.0f} s: '
                f'max temperature {result.max_temperature:.1f} °C')
        elif status == GoalStatus.STATUS_CANCELED:
            self.get_logger().warning(
                f'Test canceled after {result.elapsed:.0f} s: '
                f'max temperature {result.max_temperature:.1f} °C')
        else:
            self.get_logger().error('Test aborted by the server')

    def feedback_callback(self, feedback_msg):
        feedback = feedback_msg.feedback
        self.get_logger().info(f'{feedback.elapsed:3.0f} s: {feedback.temperature:.1f} °C')
        if (feedback.temperature > self._max_temperature and not self._cancel_requested
                and self._goal_handle is not None):
            self.get_logger().warning(
                f'Above {self._max_temperature:.1f} °C: canceling the test')
            self._goal_handle.cancel_goal_async()
            self._cancel_requested = True


def main(args=None):
    rclpy.init(args=args)
    node = StressTestClient()
    try:
        node.run()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
```

The structure is the same as the C++ client:

- **`call_async(request)`** sends the request and returns a future, and `rclpy.spin_until_future_complete(self, future, timeout_sec=5.0)` spins the node until the response arrives. After a timeout, `future.result()` is `None`. `rclpy` also has a blocking `call()`, but the ROS 2 documentation itself recommends against it, because it easily causes deadlocks: more on this in the troubleshooting section.
- **`ActionClient(self, StressTest, 'stress_test')`** creates the action client, and `send_goal_async(goal, feedback_callback=...)` sends the goal. The future contains the goal handle, whose `accepted` attribute says if the server accepted the goal.
- **`get_result_async()`** returns a future that contains both the final `status` of the goal and the `result`. The client compares the status with the constants of `action_msgs.msg.GoalStatus`. `action_msgs` is the package that defines the messages and services that actions are built on.
- **The feedback callback** receives the feedback *message*, which wraps the goal ID and the feedback: the fields we defined are in `feedback_msg.feedback`.
- **Canceling** needs the goal handle, which the feedback callback doesn't receive in Python, so the node keeps it in `self._goal_handle`. When the server publishes the first feedback message right after accepting the goal, that message may arrive before the goal handle: that's why the callback checks that `self._goal_handle` is not `None`.

### Building the Python nodes

Add the runtime dependencies to `~/ros2_ws/src/my_py_pkg/package.xml`, after the existing ones:

```xml
  <depend>rclpy</depend>
  <depend>std_msgs</depend>
  <exec_depend>action_msgs</exec_depend>
  <exec_depend>std_srvs</exec_depend>
  <exec_depend>my_interfaces</exec_depend>
```

Then declare the two executables in the `entry_points` section of `~/ros2_ws/src/my_py_pkg/setup.py`, next to the existing ones:

```python
    entry_points={
        'console_scripts': [
            'hello_node = my_py_pkg.hello_node:main',
            # ... the executables of the previous tutorials
            'cpu_stress_test = my_py_pkg.cpu_stress_test:main',
            'stress_test_client = my_py_pkg.stress_test_client:main',
        ],
    },
```

And build the package:

```bash
cd ~/ros2_ws
colcon build --symlink-install --packages-select my_py_pkg
```

### C++ and Python together

As with topics, the language doesn't matter: services and actions travel through the middleware in a format defined by their interface. Start the **Python server**:

```bash
ros2 run my_py_pkg cpu_stress_test
```

and test it with the **C++ client**, then with the Python one. All four combinations work. Python processes doing math heat a CPU as much as C++ threads, so you will see a similar temperature curve:

```bash
$ ros2 run my_cpp_pkg stress_test_client --ros-args -p duration:=3.0
[INFO] [1797107834.806725232] [stress_test_client]: Sensor check passed: 75.8 °C, 12 CPU cores
[INFO] [1797107834.806829573] [stress_test_client]: Sending the goal: 3 s stress test
[INFO] [1797107834.808104647] [stress_test_client]: Goal accepted
[INFO] [1797107834.824537359] [stress_test_client]:   0 s: 75.8 °C
[INFO] [1797107835.828727223] [stress_test_client]:   1 s: 86.0 °C
[INFO] [1797107836.825473233] [stress_test_client]:   2 s: 94.6 °C
[WARN] [1797107836.825570520] [stress_test_client]: Above 90.0 °C: canceling the test
[WARN] [1797107837.843343053] [stress_test_client]: Test canceled after 3 s: max temperature 94.6 °C
```

## Inspecting services and actions from the command line

As for topics, the `ros2` command lets you inspect and test services and actions without writing any code. Start one of the two servers, and open a new terminal.

`ros2 service list -t` lists the services and their types. Besides `check_sensor`, you see the parameter services that every node offers:

```bash
$ ros2 service list -t
/check_sensor [std_srvs/srv/Trigger]
/cpu_stress_test/describe_parameters [rcl_interfaces/srv/DescribeParameters]
/cpu_stress_test/get_parameter_types [rcl_interfaces/srv/GetParameterTypes]
/cpu_stress_test/get_parameters [rcl_interfaces/srv/GetParameters]
/cpu_stress_test/get_type_description [type_description_interfaces/srv/GetTypeDescription]
/cpu_stress_test/list_parameters [rcl_interfaces/srv/ListParameters]
/cpu_stress_test/set_parameters [rcl_interfaces/srv/SetParameters]
/cpu_stress_test/set_parameters_atomically [rcl_interfaces/srv/SetParametersAtomically]
```

`ros2 service info` counts the servers and the clients of a service. Remember: more than one server is a problem.

```bash
$ ros2 service info /check_sensor
Type: std_srvs/srv/Trigger
Clients count: 0
Services count: 1
```

`ros2 service call` is a service client: it sends a request, written in YAML, and prints the response. The request of `Trigger` is empty, so there is nothing to write:

```bash
$ ros2 service call /check_sensor std_srvs/srv/Trigger
waiting for service to become available...
requester: making request: std_srvs.srv.Trigger_Request()

response:
std_srvs.srv.Trigger_Response(success=True, message='69.9 °C, 12 CPU cores')
```

On the action side, `ros2 action list -t` and `ros2 action info` work the same way:

```bash
$ ros2 action list -t
/stress_test [my_interfaces/action/StressTest]
$ ros2 action info -t /stress_test
Action: /stress_test
Action clients: 0
Action servers: 1
    /cpu_stress_test [my_interfaces/action/StressTest]
```

`ros2 action send_goal` is an action client. With `--feedback`, it prints the feedback messages too:

```bash
$ ros2 action send_goal --feedback /stress_test my_interfaces/action/StressTest "{duration: 3.0}"
Waiting for an action server to become available...
Sending goal:
     duration: 3.0

Goal accepted with ID: db1a324b65844989ac1f0c9b5fef7372

Feedback:
    temperature: 68.875
elapsed: 6.705e-06

Feedback:
    temperature: 86.625
elapsed: 1.001942703

Feedback:
    temperature: 94.5
elapsed: 2.000091053

Result:
    max_temperature: 98.0
elapsed: 3.000088422

Goal finished with status: SUCCEEDED
```

If you press `Ctrl+C` while the goal is running, `ros2 action send_goal` cancels it before exiting, and the server logs `Cancel request received`. On both Jazzy and Lyrical, the command then prints `Executor is already spinning`: it's an error of the command-line tool, but the goal is canceled anyway. Also try an invalid goal, such as `"{duration: 5000.0}"`: the command prints `Goal was rejected.`, and the server log says why.

Finally, you can see the services and topics that the action is built on, which are hidden by default:

```bash
$ ros2 service list --include-hidden-services | grep _action
/stress_test/_action/cancel_goal
/stress_test/_action/get_result
/stress_test/_action/send_goal
$ ros2 topic list --include-hidden-topics -t | grep _action
/stress_test/_action/feedback [my_interfaces/action/StressTest_FeedbackMessage]
/stress_test/_action/status [action_msgs/msg/GoalStatusArray]
```

> :pushpin: **Note for Lyrical users**: Lyrical adds two subcommands to `ros2 action`: `echo`, which prints the messages of an action, such as its feedback and the status of its goals (the goal, cancel and result requests only appear if action introspection is enabled), and `find`, which lists the actions of a given type. They don't exist in Jazzy.

## Troubleshooting: "my client waits forever"

Services and actions fail in different ways from topics. These are the problems you will meet most often.

1. **The client waits forever for the server.** `wait_for_service()` returns `false`, or `ros2 service call` prints `waiting for service to become available...` and nothing else. As with topics, the usual cause is a name or a type that differs between the two sides: a typo, a missing namespace, or a client that uses another type. A client of the wrong type doesn't get an error; it simply never sees the server: `ros2 service call /check_sensor std_srvs/srv/SetBool` waits forever. Compare the two sides with `ros2 service list -t` and `ros2 action list -t`, and use a remapping, `--ros-args -r check_sensor:=new_name`, to fix the name without rebuilding. Of course, also check that the server is running, and that the two nodes [discover each other](/tutorials/ros2/ros2-multi-machine-networking/).

2. **The server answers late, or doesn't receive the cancel request.** Something is blocking the executor of the server. A service callback that works for a long time, or a Python `execute_callback()` in a node spun by the default single-threaded executor, keeps the executor busy: the other requests wait in the queue. I tried it with the Python server: with the default executor, a `check_sensor` call sent during a 6 s test was answered only at the end of the test, and a cancel request would wait in the same way. Keep service callbacks short and run long work in an action. In Python, also spin the node with a `MultiThreadedExecutor`, and put the callbacks that must run at the same time in a `ReentrantCallbackGroup`, as our server does.

3. **Calling a service from a callback freezes the node, or crashes it.** This is the most common service mistake. The response of a service is received by the executor, but the executor is busy running your callback, which waits for the response: a deadlock. In C++, `spin_until_future_complete()` called from a callback detects it and throws `Node '/my_node' has already been added to an executor.`; in Python, the blocking `call()` never returns, or gives up after its `timeout_sec`: on Jazzy it returns `None`, on Lyrical it raises `TimeoutError`. Inside a callback, send the request with `async_send_request()` or `call_async()` and **don't wait**: process the response in a callback, passed as the second argument of `async_send_request()` in C++, or with `future.add_done_callback()` in Python. The alternative, waiting in a callback with a multi-threaded executor and separate callback groups, is explained in [ROS 2 Executors and Callback Groups](/tutorials/ros2/ros2-executors-callback-groups/).

4. **The goal is rejected.** The server decides which goals to accept, and the client only knows that the goal was rejected, not why. Read the log of the server: a well-written server, like ours, says why it rejected each goal.

5. **The client complains about an unexpected goal response, and gets every feedback message twice.** The C++ client logs `unknown goal response, ignoring...`, the Python client `Ignoring unexpected goal response. There may be more than one action server for the action 'stress_test'`. Two action servers with the same name are running, often because one was forgotten in another terminal or in a launch file. Both accept the goal, and both run it. `ros2 action info /stress_test` shows `Action servers: 2`. The same happens with services, where `ros2 service info` shows `Services count: 2`. Stop the extra server.

6. **The goal keeps running after the client exits.** If you press `Ctrl+C` on `stress_test_client` during a test, the client exits, but the server continues the test until the end: the server doesn't know that the client is gone, and only an explicit cancel request stops a goal. `ros2 action send_goal` sends this request when you press `Ctrl+C`; our client doesn't, because after `Ctrl+C`, ROS 2 is already shut down and the client can't send anything anymore. To cancel a goal of a client that has gone away, call the hidden `cancel_goal` service. A request whose goal ID and timestamp are all zeros, the default values of an empty request `{}`, cancels **all** the goals of the server:

   ```bash
   ros2 service call /stress_test/_action/cancel_goal action_msgs/srv/CancelGoal "{}"
   ```

   On a real robot, this is a good reason to give every action server a safety limit of its own, like the maximum duration of our server: never rely only on the client to stop a goal.

## Conclusion

In this tutorial we added two communication patterns to the topics of the publisher and subscriber tutorial. A **service** is a request with a response, for short calls whose answer the client needs: it has one server and many clients, and the response goes only to the client that asked. An **action** is a goal that takes time: the server accepts or rejects it and sends **feedback** while working, the client can **cancel** it, and the goal ends with a **result** and a final state (succeeded, canceled or aborted). Under the hood, an action is three services and two topics. Use a topic for streams of data, a service for short questions, and an action for long jobs that need progress or cancel. We wrote a server that offers both and clients in C++ and Python. Along the way, we saw that the most common problems come from a blocked executor and from waiting for a response inside a callback.

## Test your knowledge

**1. A node measures the battery voltage, and a dashboard and a safety monitor need it 10 times per second. Which communication pattern should you use?**

- a) A topic
- b) A service, called 10 times per second by each node
- c) An action, with the voltage in the feedback
- d) A service for the dashboard and an action for the safety monitor

<details>
<summary>Show correct answer</summary>
<br>
<strong>a) A topic</strong><br>
It's a stream of data that more than one node needs, and nobody needs to answer. Polling a service 10 times per second costs a request and a response for every value, and every new node that needs the voltage must poll too. An action is for long jobs with a goal, not for streams.
</details>

---

**2. Your robot must drive to a docking station, a trip that takes up to two minutes, and the operator must be able to stop it. Which pattern fits best?**

- a) A topic, with the docking command
- b) A service that returns when the robot is docked
- c) An action, with the distance to the station as feedback
- d) Two topics, one for the command and one for the answer

<details>
<summary>Show correct answer</summary>
<br>
<strong>c) An action, with the distance to the station as feedback</strong><br>
The job is long, the operator wants to see the progress, and it must be possible to cancel it: these are exactly the three features of an action. A service would block its client for two minutes without any news and without a way to stop it. Building request and response with two topics means reimplementing, badly, what services and actions already do.
</details>

---

**3. Which statements about actions are correct? (select all that apply)**

- a) An action is built on three services and two topics
- b) The server can reject a goal
- c) Only one client at a time can use an action
- d) A client can cancel a goal while the server is executing it
- e) Accepting a cancel request immediately stops the code that executes the goal

<details>
<summary>Show correct answers</summary>
<br>
<strong>a, b, d</strong><br>
An action has one server and any number of clients (c is wrong). Our server rejects a new goal while a test is running, but that is a choice of our server, not a rule of actions. Accepting a cancel request only marks the goal as canceling (e is wrong): the code that executes the goal must check it, stop the work and end the goal as canceled.
</details>

---

**4. Two nodes offer a service with the same name and the same type. What happens when a client calls it?**

- a) Both servers answer, and the client receives two responses
- b) The second server fails to start with an error
- c) It's undefined which server receives the request: avoid more than one server per service name
- d) The requests are distributed between the two servers in turn

<details>
<summary>Show correct answer</summary>
<br>
<strong>c) It's undefined which server receives the request: avoid more than one server per service name</strong><br>
ROS 2 doesn't prevent you from starting the second server, so there is no error, but the documentation states that the behavior is undefined. <code>ros2 service info</code> shows how many servers a service has.
</details>

---

**5. In a C++ node that is spinning, a timer callback sends a service request, then calls `rclcpp::spin_until_future_complete()` to wait for the response. What happens?**

- a) It works, but the timer is delayed by the duration of the call
- b) It throws `std::runtime_error`, because the node has already been added to an executor
- c) The response is lost, and the future never completes
- d) It doesn't compile

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) It throws <code>std::runtime_error</code>, because the node has already been added to an executor</strong><br>
The node is already spun by the executor that runs the timer callback, and a node can belong to only one executor at a time. In Python, the blocking <code>call()</code> has the same problem, but instead of an exception it waits forever, or until its <code>timeout_sec</code>. Inside a callback, send the request asynchronously and process the response in a callback.
</details>

---

**6. A Python action server uses the default single-threaded executor, and its `execute_callback()` runs a 60 s job with a loop and `time.sleep()`. A client sends a cancel request after 10 s. What happens?**

- a) The goal is canceled after 10 s
- b) The cancel request is processed only after the execute callback has finished, so the job runs for 60 s
- c) `rclpy` raises an exception, because two callbacks can't run at the same time
- d) The server crashes

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) The cancel request is processed only after the execute callback has finished, so the job runs for 60 s</strong><br>
The only thread of the executor is busy running the execute callback, so the cancel request waits in the queue, like any other request to the node. That's why our Python server uses a <code>MultiThreadedExecutor</code>.
</details>

---

**7. You stop an action client with `Ctrl+C` while its goal is running. What happens to the goal?**

- a) The server detects that the client is gone, and cancels the goal
- b) The server aborts the goal
- c) The goal continues until the end, unless somebody sends a cancel request
- d) The goal is paused until a client reconnects

<details>
<summary>Show correct answer</summary>
<br>
<strong>c) The goal continues until the end, unless somebody sends a cancel request</strong><br>
The server doesn't track its clients: only a cancel request stops a goal. <code>ros2 action send_goal</code> sends one when you press <code>Ctrl+C</code>, and you can cancel every goal of a server by calling its hidden <code>cancel_goal</code> service with an empty request.
</details>

---

## What's next

Your nodes can now publish data, answer requests, and run long jobs. The next tutorial of this series shows how to define your own messages, services and actions, like the `StressTest` action that we wrote here, with every field type that they can use: [ROS 2 Custom Messages, Services and Actions](/tutorials/ros2/ros2-custom-interfaces/).

**Happy robotics programming!** :robot:
