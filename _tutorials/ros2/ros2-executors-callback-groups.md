---
title: "ROS 2 Executors and Callback Groups: Avoid Deadlocks"
last_modified_at: 2027-01-02 12:00:00 +01:00
date: 2027-01-02 12:00:00 +01:00
short_title: "ROS 2 Executors and Callback Groups"
description: "Call a ROS 2 service from a callback without deadlocks: executors and callback groups in C++ and Python, from Humble to Lyrical, and Lyrical's AsyncNode."
excerpt: "Your node freezes when a callback calls a service, even with a MultiThreadedExecutor? See why, and how callback groups fix it on Humble, Jazzy and Lyrical."
author: "Walter Lucetti"
index: 1095
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/ros2/ros2-executors-callback-groups.jpg
  overlay_flip: true
  teaser: /assets/images/ros2/ros2-executors-callback-groups.jpg
  og_image_alt: "ROS 2 logo above the title ROS 2 Executors and Callback Groups: Avoid Deadlocks, with callbacks running on one thread and on three threads"
  actions:
    - label: "<i class='fas fa-globe'></i> Official ROS 2 Website"
      url: "https://www.ros.org/"
      target: _blank
    - label: "<i class='fas fa-book'></i> ROS 2 Executors Docs"
      url: "https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Executors.html"
      target: _blank
    - label: "<i class='fas fa-book'></i> Callback Groups Docs"
      url: "https://docs.ros.org/en/jazzy/How-To-Guides/Using-callback-groups.html"
      target: _blank
layout: single
classes: single
categories:
  - "Tutorials"
tags:
  - "ROS 2"
  - "C++"
  - "Python"
---

## Introduction

Your node works. Then you add one service call inside a timer callback, and the whole node freezes: no error, no crash, just silence. You read that a multi-threaded executor solves the problem, you switch to it, and the node still freezes.

This is one of the most common traps of ROS 2, and [ROS 2 Services and Actions in C++ and Python](/tutorials/ros2/ros2-services-actions/) left it open: the advice there was simply not to wait inside a callback. In this tutorial we see why, and what to do when you really need to wait. The answer is in two parts of ROS 2 that work behind every `spin()`: the **executor**, which decides *which thread* runs your callbacks, and the **callback groups**, which decide *which callbacks may run at the same time*. You need both: changing only one of them doesn't fix the freeze.

We build a small node that reproduces the problem on purpose. The executor, the callback group and the way to call the service are parameters, so you can try every combination without changing the code.

By the end of this tutorial you will be able to:

- Explain what an executor does, and choose between the single-threaded, multi-threaded and events executors.
- Use Mutually Exclusive and Reentrant callback groups, and know what the default group does.
- Call a service from a callback without deadlocks, in C++ and Python.
- Answer a service request later, when the answer depends on another service.
- Use `AsyncNode`, the new `asyncio` node of Lyrical.
- Know what changes between **Humble**, **Jazzy** and **Lyrical**.

## Prerequisites

1. **ROS 2 installed**: follow my [Install ROS 2 on Ubuntu: Jazzy, Lyrical and Humble](/tutorials/ros2/installing-ros2/) tutorial if needed. I built and ran all the code of this tutorial on **Humble**, **Jazzy** and **Lyrical**, except the `AsyncNode` example, which needs Lyrical.
2. **The `my_cpp_pkg` and `my_py_pkg` packages** of [ROS 2 Workspaces, Packages and colcon Explained](/tutorials/ros2/ros2-workspaces-packages-colcon/).
3. **Services**, from [ROS 2 Services and Actions in C++ and Python](/tutorials/ros2/ros2-services-actions/): servers, clients, requests and futures.

## Humble, Jazzy and Lyrical: what changes

The concepts are the same on the three distributions, and so is the behavior of the examples, except for the events executor and `AsyncNode`, which Humble doesn't have. The tools around them change more, and many answers that you find online are valid only for one distribution. Here is the summary. Don't worry if some names are new: the next sections explain them, and you can come back to this table when you need it.

| | Humble | Jazzy | Lyrical |
| :--- | :--- | :--- | :--- |
| `SingleThreadedExecutor`, `MultiThreadedExecutor` (C++ and Python) | Yes | Yes | Yes |
| `StaticSingleThreadedExecutor` (C++) | Yes | Yes | **Removed** |
| `EventsCBGExecutor` (C++) | No | Yes, in updated installations | Yes |
| `EventsExecutor` in `rclpy.experimental` (Python) | No | Yes, in updated installations | Yes |
| `AsyncNode` in `rclpy.experimental` (Python) | No | No | **Yes, new** |
| Blocking Python `client.call()` with no response | Waits forever: there is no timeout argument | Waits forever by default; with `timeout_sec`, returns `None` | Waits forever by default; with `timeout_sec`, raises `TimeoutError` |
| QoS argument of the C++ `create_client()` | `rmw_qos_profile_t` | `rclcpp::QoS`, or the old `rmw_qos_profile_t` | `rclcpp::QoS` only |
| Choosing the executor of a component container | One executable per executor | One executable per executor | `component_container --executor-type` |

I checked the table on `rclcpp` 16.0.23 (Humble), 28.1.22 (Jazzy) and 32.0.2 (Lyrical). The official Lyrical documentation presents `EventsCBGExecutor` as available from Lyrical onward, but the current Jazzy packages include it too. If the compiler doesn't find its header on Jazzy, update your installation.

## What an executor does

A ROS 2 node doesn't run by itself. It only declares what to do when something happens: a timer expires, a message arrives, a service receives a request, a response comes back. Each of these functions is a **callback**, and the **executor** is the object that calls them. It repeats the same loop until the node shuts down:

1. Wait until at least one callback is ready.
2. Pick a ready callback that is allowed to run.
3. Run it on one of its threads.

When you write `rclcpp::spin(node)` or `rclpy.spin(node)`, you use an executor without seeing it. In C++, `spin()` is a shortcut for these lines:

```cpp
rclcpp::executors::SingleThreadedExecutor executor;
executor.add_node(node);
executor.spin();
```

One thread means one callback at a time. While a callback runs, every other callback of the node waits, even a 10 Hz timer that should never be late. Messages wait too, and if too many arrive in the meantime, the oldest ones are lost, according to the [QoS history depth](/tutorials/ros2/understanding-ros2-qos/). Click on the diagram below to expand it:

{% include figure popup=true image_path="/assets/images/tutorials/ros2_executors_callback_groups/executor-threads.svg" alt="Animated timeline of the callbacks of a node. With a SingleThreadedExecutor, one thread runs the heartbeat, a slow image callback, the heartbeat again, the odometry and a response, one after the other, and the second heartbeat waits for the slow image callback. With a MultiThreadedExecutor and callbacks in different groups, one thread runs the heartbeat at regular intervals, a second thread runs the slow image callback, and a third thread runs the odometry and the response." caption="With one thread, a slow callback delays all the others. With more threads, callbacks of different groups run in parallel." %}

### The executors you can choose

- **`SingleThreadedExecutor`**: the default one. Callbacks run one at a time. If all your callbacks are short, it's all you need.
- **`MultiThreadedExecutor`**: a pool of threads, by default one per CPU core. On a computer, or in a container, limited to one core, that can mean a single thread: if your node needs two, ask for them in the constructor. It *can* run callbacks in parallel, but only if their callback groups allow it, as we see in the next section.
- **`EventsCBGExecutor`** (C++, Jazzy and Lyrical): the other executors check all the entities of the node every time they wake up, while this one receives an event only from those that are ready. According to the [Lyrical release notes](https://docs.ros.org/en/lyrical/Releases/Release-Lyrical-Luth.html){:target="_blank"}, it uses 10% to 15% less CPU. By default it's multi-threaded, and it follows the same rules for the callback groups.
- **`StaticSingleThreadedExecutor`** (C++, Humble and Jazzy): a single-threaded executor that reduces the cost of scanning the node. Lyrical removed it, so use it only in code that will stay on Humble.

To use `EventsCBGExecutor` with a single thread, pass `1` as the number of threads:

```cpp
rclcpp::executors::EventsCBGExecutor executor(rclcpp::ExecutorOptions(), 1);
```

Be careful if your node is often overloaded: the queue of this executor has no size limit, so it can keep growing, as the [official documentation](https://docs.ros.org/en/lyrical/ROS-Framework/client-libraries/About-Executors/About-Executors.html#the-callback-group-events-executor){:target="_blank"} warns.

In Python, `rclpy` has the first two, and, on Jazzy and Lyrical, an experimental single-threaded `EventsExecutor`. Unlike all the others, it **ignores the callback groups**, so the rules of the next sections don't apply to it: a node that works there can freeze with another executor.

> :warning: **Python threads are not parallel computing**: the GIL (Global Interpreter Lock) lets only one thread at a time run Python code. A Python `MultiThreadedExecutor` helps when callbacks **wait** (for a response, a file, the network), not when they compute. For heavy work, use C++ or a separate process.

## Callback groups: Mutually Exclusive and Reentrant

Every timer, subscription, service and client belongs to a **callback group**. There are two types:

- **Mutually Exclusive**: only one callback of the group runs at a time. The others wait, even if the executor has free threads.
- **Reentrant**: no limits. The callbacks of the group can run in parallel, and even the same callback can overlap with itself. I tried a 100 ms timer whose callback takes 350 ms: four copies were running together, while in a Mutually Exclusive group there was always one.

Callbacks of **different** groups can always run in parallel, if the executor has enough threads.

If you don't choose a group, the callback goes into the **default callback group** of the node, which is **Mutually Exclusive**. This is the detail that catches everybody: with a `MultiThreadedExecutor` and no explicit groups, all the callbacks of a node are in the same Mutually Exclusive group, so they still run one at a time. You have twelve threads, and eleven do nothing. The one exception that we have met in this series is the `execute_callback()` of a Python action server, which `rclpy` runs outside any group.

Creating a group takes one line, and the group is then an argument of the function that creates the entity:

```cpp
// C++
group_ = create_callback_group(rclcpp::CallbackGroupType::MutuallyExclusive);
timer_ = create_wall_timer(5s, callback, group_);
```

```python
# Python
self._group = MutuallyExclusiveCallbackGroup()
self._timer = self.create_timer(5.0, callback, callback_group=self._group)
```

For a C++ client, the group comes after the QoS argument, whose type depends on the distribution:

```cpp
// Humble
client_ = create_client<Trigger>("check_sensor", rmw_qos_profile_services_default, group_);
// Jazzy and Lyrical
client_ = create_client<Trigger>("check_sensor", rclcpp::ServicesQoS(), group_);
```

> :pushpin: **Note**: store the group in a member of the class. The executor doesn't keep it alive: in C++, if the group is destroyed, its callbacks are never called, and you get no error.

## The example: a sensor supervisor

Two nodes are enough to see everything:

- **`slow_sensor`** offers the service `check_sensor`, which takes 1 second to answer.
- **`sensor_supervisor`** calls `check_sensor` every 5 seconds from a **timer callback**. It also has a **heartbeat**, a 10 Hz timer that stands for the work that must never stop, such as sending the motor commands. If the heartbeat is late, the node logs for how long it was blocked.

Three parameters select the configuration:

| Parameter | Values | Meaning |
| :--- | :--- | :--- |
| `executor` | `single`, `multi`, `events` (C++ only) | The executor that spins the node |
| `group` | `default`, `separate`, `reentrant` | The callback group of the timer that calls the service |
| `mode` | `wait`, `callback`, `await` (Python only) | How the callback handles the response |

### The slow service

One server is enough for both languages. Create `~/ros2_ws/src/my_py_pkg/my_py_pkg/slow_sensor.py`:

```python
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_srvs.srv import Trigger


class SlowSensor(Node):

    def __init__(self):
        super().__init__('slow_sensor')
        self._service = self.create_service(Trigger, 'check_sensor', self.check_sensor)

    def check_sensor(self, request, response):
        time.sleep(1.0)  # a real sensor check: slow, and out of our control
        response.success = True
        response.message = 'sensor OK'
        return response


def main(args=None):
    rclpy.init(args=args)
    node = SlowSensor()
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

### The supervisor in C++

Create `~/ros2_ws/src/my_cpp_pkg/src/sensor_supervisor.cpp`:

```cpp
#include <chrono>
#include <functional>
#include <future>
#include <memory>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "std_srvs/srv/trigger.hpp"

// The events executor exists on Jazzy and Lyrical, not on Humble
#if __has_include("rclcpp/executors/events_cbg_executor/events_cbg_executor.hpp")
#include "rclcpp/executors/events_cbg_executor/events_cbg_executor.hpp"
#define HAS_EVENTS_CBG_EXECUTOR
#endif

using namespace std::chrono_literals;
using Trigger = std_srvs::srv::Trigger;

class SensorSupervisor : public rclcpp::Node
{
public:
  SensorSupervisor()
  : Node("sensor_supervisor")
  {
    declare_parameter("executor", "single");
    const auto group = declare_parameter("group", "default");
    const auto mode = declare_parameter("mode", "wait");

    // nullptr means "the default callback group of the node"
    if (group == "separate") {
      check_group_ = create_callback_group(rclcpp::CallbackGroupType::MutuallyExclusive);
    } else if (group == "reentrant") {
      check_group_ = create_callback_group(rclcpp::CallbackGroupType::Reentrant);
    }

    // The client and the heartbeat stay in the default group
    client_ = create_client<Trigger>("check_sensor");
    last_beat_ = std::chrono::steady_clock::now();
    heartbeat_timer_ = create_wall_timer(100ms, [this]() {heartbeat();});

    // Only the timer that calls the service goes into the chosen group
    if (mode == "callback") {
      check_timer_ = create_wall_timer(5s, [this]() {check_with_callback();}, check_group_);
    } else {
      check_timer_ = create_wall_timer(5s, [this]() {check_and_wait();}, check_group_);
    }
  }

private:
  void heartbeat()
  {
    const auto now = std::chrono::steady_clock::now();
    const std::chrono::duration<double> gap = now - last_beat_;
    last_beat_ = now;
    if (gap > 300ms) {
      RCLCPP_WARN(get_logger(), "Heartbeat was blocked for %.1f s", gap.count());
    }
  }

  // Send the request, then block this callback until the response arrives
  void check_and_wait()
  {
    RCLCPP_INFO(get_logger(), "Checking the sensor, and waiting");
    auto future = client_->async_send_request(std::make_shared<Trigger::Request>());
    if (future.wait_for(3s) != std::future_status::ready) {
      client_->remove_pending_request(future);
      RCLCPP_ERROR(get_logger(), "No response after 3 s");
      return;
    }
    RCLCPP_INFO(get_logger(), "Response: %s", future.get()->message.c_str());
  }

  // Send the request and return: the executor calls the lambda with the response
  void check_with_callback()
  {
    RCLCPP_INFO(get_logger(), "Checking the sensor, without waiting");
    client_->async_send_request(
      std::make_shared<Trigger::Request>(),
      [this](rclcpp::Client<Trigger>::SharedFuture future) {
        RCLCPP_INFO(get_logger(), "Response: %s", future.get()->message.c_str());
      });
  }

  rclcpp::CallbackGroup::SharedPtr check_group_;
  rclcpp::Client<Trigger>::SharedPtr client_;
  rclcpp::TimerBase::SharedPtr heartbeat_timer_;
  rclcpp::TimerBase::SharedPtr check_timer_;
  std::chrono::steady_clock::time_point last_beat_;
};

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<SensorSupervisor>();
  const auto type = node->get_parameter("executor").as_string();

  std::unique_ptr<rclcpp::Executor> executor;
  if (type == "multi") {
    executor = std::make_unique<rclcpp::executors::MultiThreadedExecutor>();
#ifdef HAS_EVENTS_CBG_EXECUTOR
  } else if (type == "events") {
    executor = std::make_unique<rclcpp::executors::EventsCBGExecutor>();
#endif
  } else {
    executor = std::make_unique<rclcpp::executors::SingleThreadedExecutor>();
  }

  executor->add_node(node);
  executor->spin();
  rclcpp::shutdown();
  return 0;
}
```

Three things to notice:

- **Only the check timer changes group.** The client and the heartbeat always stay in the default group.
- **`check_and_wait()`** blocks its thread with `future.wait_for(3s)`. Always use a timeout: with `future.get()` alone, a deadlock lasts forever. After a timeout, `remove_pending_request()` forgets the request; otherwise, the client would keep it in memory.
- **`__has_include`** compiles the events executor only where it exists, so the same file builds on Humble too. There, `executor:=events` falls back to the single-threaded executor.

### The supervisor in Python

Create `~/ros2_ws/src/my_py_pkg/my_py_pkg/sensor_supervisor.py`:

```python
import threading
import time

import rclpy
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup, ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException
from rclpy.executors import MultiThreadedExecutor, SingleThreadedExecutor
from rclpy.node import Node
from std_srvs.srv import Trigger


class SensorSupervisor(Node):

    def __init__(self):
        super().__init__('sensor_supervisor')
        self.declare_parameter('executor', 'single')
        group = self.declare_parameter('group', 'default').value
        mode = self.declare_parameter('mode', 'wait').value

        # None means "the default callback group of the node"
        self._check_group = None
        if group == 'separate':
            self._check_group = MutuallyExclusiveCallbackGroup()
        elif group == 'reentrant':
            self._check_group = ReentrantCallbackGroup()

        # The client and the heartbeat stay in the default group
        self._client = self.create_client(Trigger, 'check_sensor')
        self._last_beat = time.monotonic()
        self._heartbeat_timer = self.create_timer(0.1, self.heartbeat)

        # Only the timer that calls the service goes into the chosen group
        check = {
            'wait': self.check_and_wait,
            'callback': self.check_with_callback,
            'await': self.check_with_await,
        }[mode]
        self._check_timer = self.create_timer(5.0, check, callback_group=self._check_group)

    def heartbeat(self):
        now = time.monotonic()
        gap = now - self._last_beat
        self._last_beat = now
        if gap > 0.3:
            self.get_logger().warning(f'Heartbeat was blocked for {gap:.1f} s')

    def check_and_wait(self):
        """Send the request, then block this callback until the response arrives."""
        self.get_logger().info('Checking the sensor, and waiting')
        done = threading.Event()
        future = self._client.call_async(Trigger.Request())
        future.add_done_callback(lambda _: done.set())
        if not done.wait(timeout=3.0):
            self._client.remove_pending_request(future)
            self.get_logger().error('No response after 3 s')
            return
        self.get_logger().info(f'Response: {future.result().message}')

    def check_with_callback(self):
        """Send the request and return: the executor runs on_response() later."""
        self.get_logger().info('Checking the sensor, without waiting')
        future = self._client.call_async(Trigger.Request())
        future.add_done_callback(self.on_response)

    def on_response(self, future):
        self.get_logger().info(f'Response: {future.result().message}')

    async def check_with_await(self):
        """Send the request and suspend this callback until the response arrives."""
        self.get_logger().info('Checking the sensor, with await')
        response = await self._client.call_async(Trigger.Request())
        self.get_logger().info(f'Response: {response.message}')


def main(args=None):
    rclpy.init(args=args)
    node = SensorSupervisor()
    if node.get_parameter('executor').value == 'multi':
        executor = MultiThreadedExecutor()
    else:
        executor = SingleThreadedExecutor()
    executor.add_node(node)
    try:
        executor.spin()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
```

`check_and_wait()` uses `call_async()` and a `threading.Event` instead of the blocking `call()`, because on Humble `call()` has no timeout. On Jazzy and Lyrical you can also use `self._client.call(Trigger.Request(), timeout_sec=3.0)`, but handle the timeout: Jazzy returns `None`, Lyrical raises `TimeoutError`.

### Building

Add `<depend>std_srvs</depend>` to the `package.xml` of both packages, if it's not there yet. Then add these lines to `~/ros2_ws/src/my_cpp_pkg/CMakeLists.txt`, before the `if(BUILD_TESTING)` block:

```cmake
find_package(std_srvs REQUIRED)

add_executable(sensor_supervisor src/sensor_supervisor.cpp)
target_link_libraries(sensor_supervisor ${rclcpp_TARGETS} ${std_srvs_TARGETS})

install(TARGETS
  sensor_supervisor
  DESTINATION lib/${PROJECT_NAME})
```

And add these entry points to `~/ros2_ws/src/my_py_pkg/setup.py`:

```python
            'slow_sensor = my_py_pkg.slow_sensor:main',
            'sensor_supervisor = my_py_pkg.sensor_supervisor:main',
```

Now build the two packages:

```bash
cd ~/ros2_ws
colcon build --symlink-install --packages-select my_cpp_pkg my_py_pkg
```

## Calling a service from a callback

Start the slow service in a terminal, and leave it running:

```bash
source ~/ros2_ws/install/setup.bash
ros2 run my_py_pkg slow_sensor
```

### Why the service call deadlocks

In a second terminal, start the supervisor with its default parameters: single-threaded executor, default group, and a callback that waits. The first check starts after 5 seconds.

```bash
source ~/ros2_ws/install/setup.bash
ros2 run my_cpp_pkg sensor_supervisor
```

```bash
[INFO] [1798895095.633766512] [sensor_supervisor]: Checking the sensor, and waiting
[ERROR] [1798895098.634127055] [sensor_supervisor]: No response after 3 s
[WARN] [1798895098.634264290] [sensor_supervisor]: Heartbeat was blocked for 3.1 s
```

The service answers in 1 second, but the supervisor never gets the response. The response is a callback too: somebody must take it from the middleware and complete the future. That's the job of the executor, and its only thread is inside `check_and_wait()`, waiting for that same future. This is a **deadlock**: the callback waits for the response, and the response waits for the callback to end. Meanwhile, the heartbeat is dead for 3 seconds. On a real robot, those could be 3 seconds without motor commands.

> :bulb: **Tip**: in the next experiments, leave `slow_sensor` running, and stop the supervisor with `Ctrl+C` before starting it again. I use the C++ node, but the Python one accepts the same parameters: just replace `my_cpp_pkg` with `my_py_pkg`.

### Why a MultiThreadedExecutor is not enough

The intuitive fix is to add threads:

```bash
ros2 run my_cpp_pkg sensor_supervisor --ros-args -p executor:=multi
```

```bash
[INFO] [1798895095.685798626] [sensor_supervisor]: Checking the sensor, and waiting
[ERROR] [1798895098.686037894] [sensor_supervisor]: No response after 3 s
[WARN] [1798895098.686151104] [sensor_supervisor]: Heartbeat was blocked for 3.1 s
```

Nothing changed. There are plenty of free threads, but the timer, the client and the heartbeat are all in the default group, which is Mutually Exclusive. As long as `check_and_wait()` runs, nothing else in the group is allowed to start:

{% include figure popup=true image_path="/assets/images/tutorials/ros2_executors_callback_groups/deadlock.svg" alt="Animated diagram of the deadlock. In the sensor_supervisor node, the check timer, the client response and the heartbeat timer share the default group. Thread 1 of the MultiThreadedExecutor runs check_and_wait, sends the request to the slow_sensor node and waits. The response comes back to the client, but the group is busy, so threads 2 and 3 stay idle. Neither the response nor the heartbeat can run, and after 3 seconds the wait times out." caption="The deadlock: thread 1 waits for a response that no other thread is allowed to take, because the group is busy." %}

### Solution 1: don't wait

The best solution is to remove the wait. Send the request, tell ROS 2 what to do with the response, and return:

```bash
ros2 run my_cpp_pkg sensor_supervisor --ros-args -p mode:=callback
```

```bash
[INFO] [1798895095.703133189] [sensor_supervisor]: Checking the sensor, without waiting
[INFO] [1798895096.703972987] [sensor_supervisor]: Response: sensor OK
```

The response arrives after 1 second, and there is no warning: the heartbeat never stopped. This works with **any executor and any group**, even with a single thread, because no callback ever blocks. In C++ the code is in `check_with_callback()`, which passes a lambda to `async_send_request()`; in Python, `add_done_callback()` does the same. **Make this your default choice.**

The price is that the logic is split into two functions. And since nobody waits, nobody notices if the response never comes: if the server can die, add a timer that checks for late responses and forgets them with `remove_pending_request()`, otherwise the client keeps every unanswered request in memory.

### Solution 2: wait in a separate callback group

Sometimes you need to wait, for example in a sequence of calls where each one depends on the previous one. Then you need **both** ingredients:

```bash
ros2 run my_cpp_pkg sensor_supervisor --ros-args -p executor:=multi -p group:=separate
```

```bash
[INFO] [1798895095.795768522] [sensor_supervisor]: Checking the sensor, and waiting
[INFO] [1798895096.796830015] [sensor_supervisor]: Response: sensor OK
```

- The **separate group** allows the response to run while the timer callback waits.
- The **multi-threaded executor** provides a second thread to run it.

{% include figure popup=true image_path="/assets/images/tutorials/ros2_executors_callback_groups/separate-group.svg" alt="Animated diagram of the solution. In the sensor_supervisor node, the check timer is alone in check_group_, while the client response and the heartbeat timer are in the default group. Thread 1 of the MultiThreadedExecutor runs check_and_wait, sends the request to the slow_sensor node and waits. Thread 3 keeps running the heartbeat. When the response comes back, the default group is free, so thread 2 takes it and wakes up thread 1, which ends with the response." caption="The fix: the callback that waits is alone in its group, so another thread can take the response, and the heartbeat continues." %}

The rule to remember: **the callback that waits, and the client it waits for, must not share a Mutually Exclusive group**. I prefer to move the callback that waits, rather than the client, because this also frees the heartbeat and everything else in the default group.

`group:=reentrant` works as well, but the check could then overlap with itself if it lasted longer than its period. A Mutually Exclusive group of its own is the safer choice.

Every callback that waits occupies one thread. If four callbacks can wait at the same time, an executor with four threads is stuck again, even with perfect groups.

### Python `await`: one thread is enough

Python has a third way. An `async def` callback can `await` the future: the callback is suspended, and its thread goes back to the executor. So a single thread should be enough, without any group. Let's see:

```bash
ros2 run my_py_pkg sensor_supervisor --ros-args -p mode:=await
```

```bash
[INFO] [1798895112.673038724] [sensor_supervisor]: Checking the sensor, with await
```

And then nothing, forever. No response, no timeout, and no heartbeat warning, because the heartbeat never runs again. `await` releases the **thread**, but not the **group**: for the executor, the suspended callback is still running, so the default group stays busy and the response can't be processed. This is the worst case of this tutorial, because the node looks alive, and logs nothing.

With a separate group it works, and the single-threaded executor is enough:

```bash
ros2 run my_py_pkg sensor_supervisor --ros-args -p mode:=await -p group:=separate
```

```bash
[INFO] [1798895112.841002312] [sensor_supervisor]: Checking the sensor, with await
[INFO] [1798895113.843340403] [sensor_supervisor]: Response: sensor OK
```

One problem remains: this `await` has **no timeout**. If the server dies, the callback stays suspended forever, its group stays busy, and the check never runs again, with nothing in the log. In a real node, add a timer that ends the wait. It must be in a group that is not busy, like the default one here:

```python
    async def check_with_await(self):
        future = self._client.call_async(Trigger.Request())
        timeout = self.create_timer(
            3.0, lambda: future.done() or future.set_exception(TimeoutError()))
        try:
            response = await future
            self.get_logger().info(f'Response: {response.message}')
        except TimeoutError:
            self.get_logger().error('No response after 3 s')
        finally:
            self.destroy_timer(timeout)
```

### All the combinations

I ran these combinations on Humble, Jazzy and Lyrical, and the results are the same on the three distributions:

| In the timer callback | Group of the timer | Single-threaded | Multi-threaded |
| :--- | :--- | :--- | :--- |
| Wait for the response | Default | :x: Timeout | :x: Timeout |
| Wait for the response | Separate | :x: Timeout | :white_check_mark: Works |
| Wait for the response | Reentrant | :x: Timeout | :white_check_mark: Works |
| `await` (Python) | Default | :x: Blocked forever | :x: Blocked forever |
| `await` (Python) | Separate | :white_check_mark: Works | :white_check_mark: Works |
| Response in a callback | Any | :white_check_mark: Works | :white_check_mark: Works |

In C++, `EventsCBGExecutor` with its default threads gives the results of the multi-threaded column. And this is what happens to the heartbeat in the meantime:

{% include figure popup=true image_path="/assets/images/tutorials/ros2_executors_callback_groups/call-from-callback-timeline.svg" alt="Animated timelines of four configurations, with the 10 Hz heartbeat and a service call whose response arrives after 1 second. Waiting in the default group: the heartbeat stops for 3 seconds, until the timeout, and the response can't run. Python await in the default group: the callback never completes and the heartbeat never comes back. Response in a callback: the heartbeat never stops, and the response is processed after 1 second. Waiting in a separate group with a MultiThreadedExecutor: the heartbeat never stops, and the response is processed after 1 second." caption="The same service call in four configurations: in the first two, the response arrives, but no thread is allowed to process it." %}

> :warning: **Warning**: don't call `spin_until_future_complete()` inside a callback to solve the problem. In C++ it throws `Node '/my_node' has already been added to an executor`, because the node is already spinning. In Python it can be worse: if you created the executor yourself, as in this tutorial, the call removes the node from it, and all its callbacks stop **with no error**.

## Calling a service from a service callback

The same problem exists on the server side. Imagine a service `robot_ready`, whose answer depends on `check_sensor`: its callback must call another service before it can respond.

In C++, a service callback can **defer** its response. If it takes the service and the request ID as arguments, and no response, ROS 2 sends nothing when the callback returns. You send the response when you have it, with `send_response()`. Create `~/ros2_ws/src/my_cpp_pkg/src/robot_ready.cpp`:

```cpp
#include <memory>

#include "rclcpp/rclcpp.hpp"
#include "std_srvs/srv/trigger.hpp"

using Trigger = std_srvs::srv::Trigger;

class RobotReady : public rclcpp::Node
{
public:
  RobotReady()
  : Node("robot_ready")
  {
    client_ = create_client<Trigger>("check_sensor");

    // No response argument: this callback promises to send the response later
    service_ = create_service<Trigger>(
      "robot_ready",
      [this](
        const std::shared_ptr<rclcpp::Service<Trigger>> service,
        const std::shared_ptr<rmw_request_id_t> request_id,
        const std::shared_ptr<Trigger::Request>) {
        if (!client_->service_is_ready()) {
          Trigger::Response response;
          response.message = "check_sensor is not available";
          service->send_response(*request_id, response);
          return;
        }
        client_->async_send_request(
          std::make_shared<Trigger::Request>(),
          [service, request_id](rclcpp::Client<Trigger>::SharedFuture future) {
            Trigger::Response response;
            response.success = future.get()->success;
            response.message = "Sensor: " + future.get()->message;
            service->send_response(*request_id, response);
          });
      });
  }

private:
  rclcpp::Client<Trigger>::SharedPtr client_;
  rclcpp::Service<Trigger>::SharedPtr service_;
};

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<RobotReady>());
  rclcpp::shutdown();
  return 0;
}
```

Nothing waits here, so `rclcpp::spin()` and the default group are enough. Make sure that every path in the code sends a response: a forgotten `send_response()` is a client that waits forever. The `service_is_ready()` check covers a missing sensor service, but not one that dies after the request. In a real node, add a timer that sends a failure response and calls `remove_pending_request()`.

In Python, make the service callback `async` and `await` the other service. Create `~/ros2_ws/src/my_py_pkg/my_py_pkg/robot_ready.py`:

```python
import rclpy
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_srvs.srv import Trigger


class RobotReady(Node):

    def __init__(self):
        super().__init__('robot_ready')
        # The client must not share the group of the service that awaits it
        self._client_group = MutuallyExclusiveCallbackGroup()
        self._client = self.create_client(
            Trigger, 'check_sensor', callback_group=self._client_group)
        self._service = self.create_service(Trigger, 'robot_ready', self.robot_ready)

    async def robot_ready(self, request, response):
        if not self._client.service_is_ready():
            response.message = 'check_sensor is not available'
            return response
        sensor = await self._client.call_async(Trigger.Request())
        response.success = sensor.success
        response.message = f'Sensor: {sensor.message}'
        return response


def main(args=None):
    rclpy.init(args=args)
    node = RobotReady()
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

Here it's the client that goes into its own group, but the rule is the same: the callback that awaits and its client don't share a Mutually Exclusive group. This `await` has no timeout either, so protect it with a timer, as we did above, before you use it on a robot. The service callback is in the default group, so the timer needs another one, such as `self._client_group`.

Add the new executable to the `CMakeLists.txt` of `my_cpp_pkg`, after the previous lines:

```cmake
add_executable(robot_ready src/robot_ready.cpp)
target_link_libraries(robot_ready ${rclcpp_TARGETS} ${std_srvs_TARGETS})

install(TARGETS
  robot_ready
  DESTINATION lib/${PROJECT_NAME})
```

And the entry point to the `setup.py` of `my_py_pkg`:

```python
            'robot_ready = my_py_pkg.robot_ready:main',
```

Build the two packages again with the same `colcon` command. Then, with `slow_sensor` still running, start the node:

```bash
ros2 run my_cpp_pkg robot_ready   # or: ros2 run my_py_pkg robot_ready
```

And call the service from another terminal:

```bash
ros2 service call /robot_ready std_srvs/srv/Trigger
```

```bash
response:
std_srvs.srv.Trigger_Response(success=True, message='Sensor: sensor OK')
```

## AsyncNode: asyncio for ROS 2 (Lyrical only)

> :warning: **Lyrical only**: `AsyncNode` doesn't exist on Humble or Jazzy. It's also marked as **experimental**, in the `rclpy.experimental` module, so its API can still change. It requires Python 3.12 or newer, and it doesn't support actions yet.

All the rules that we have seen exist because `rclpy` has its own executor. Python, however, already has a standard tool for programs that wait for many things at the same time: `asyncio`. **`AsyncNode`** is a node that runs directly on the `asyncio` event loop, with no executor and no callback groups. This is our supervisor, in `~/ros2_ws/src/my_py_pkg/my_py_pkg/sensor_supervisor_async.py`:

```python
import asyncio
import time

import rclpy
from rclpy.experimental import AsyncNode
from std_srvs.srv import Trigger


class SensorSupervisor(AsyncNode):

    def __init__(self):
        super().__init__('sensor_supervisor')
        self._client = self.create_client(Trigger, 'check_sensor')
        self._last_beat = time.monotonic()
        self._heartbeat_timer = self.create_timer(0.1, self.heartbeat)
        self._check_timer = self.create_timer(5.0, self.check_sensor)

    def heartbeat(self):
        now = time.monotonic()
        gap = now - self._last_beat
        self._last_beat = now
        if gap > 0.3:
            self.get_logger().warning(f'Heartbeat was blocked for {gap:.1f} s')

    async def check_sensor(self):
        self.get_logger().info('Checking the sensor, with AsyncNode')
        try:
            async with asyncio.timeout(3.0):
                response = await self._client.call(Trigger.Request())
        except TimeoutError:
            self.get_logger().error('No response after 3 s')
            return
        self.get_logger().info(f'Response: {response.message}')


async def run_node(args=None):
    with rclpy.init(args=args):
        await SensorSupervisor().run()


def main(args=None):
    try:
        asyncio.run(run_node(args))
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
```

Add the entry point to `setup.py`, build again, and start the node while `slow_sensor` is running:

```python
            'sensor_supervisor_async = my_py_pkg.sensor_supervisor_async:main',
```

```bash
ros2 run my_py_pkg sensor_supervisor_async
```

```bash
[INFO] [1798895144.535231386] [sensor_supervisor]: Checking the sensor, with AsyncNode
[INFO] [1798895145.537648970] [sensor_supervisor]: Response: sensor OK
```

Why is it useful?

- **The deadlock of this tutorial disappears.** You write `response = await client.call(request)` in any `async def` callback, and it works. There is no group to remember, and the heartbeat continues during the wait.
- **Timeouts are easy.** `asyncio.timeout(3.0)` is enough, instead of the extra timer of a normal node. I stopped `slow_sensor`, and the node logged `No response after 3 s`, then tried again at the next check.
- **It works with the `asyncio` libraries.** Web servers, HTTP and MQTT clients, and database drivers can run in the same event loop as your node, without extra threads. Think of a node that connects a robot to a web dashboard.
- **It uses less CPU than the two standard executors**, and about as much as `EventsExecutor`. I measured a node with only an empty 200 Hz timer, on my laptop (AMD Ryzen 5 5600H) with Lyrical. The numbers show the cost of the executor alone: in a real node, your callbacks and messages add to it.

  | Python executor | CPU of one core |
  | :--- | :--- |
  | `SingleThreadedExecutor` | 9.5% |
  | `MultiThreadedExecutor` | 12.2% |
  | `EventsExecutor` (experimental) | 2.8% |
  | `AsyncNode` (experimental) | 2.9% |

One limit remains. The event loop has a single thread, so a callback that **blocks**, with `time.sleep()` or a long computation, still stops the whole node. To wait, use `await self.get_clock().sleep()`, which also follows the simulation time; for a blocking function, use `await asyncio.to_thread(function)`. The [official AsyncNode tutorial](https://docs.ros.org/en/lyrical/ROS-Framework/nodes/Working-with-nodes/Writing-An-Async-Node-With-Asyncio-Python.html){:target="_blank"} shows more examples.

Should you use it? For a new Python node on Lyrical that calls services or talks to the network, it's worth trying. If your node must also run on Jazzy or Humble, or uses actions, stay with `Node` and the groups.

## Shared data: when you need a mutex

With a single-threaded executor, two callbacks never run together, and your member variables are safe. As soon as callbacks can run in parallel, those variables are no longer safe by default:

- **Callbacks in the same Mutually Exclusive group**: safe. The group works like a mutex, and the executor manages it for you.
- **Callbacks in different groups, or in a Reentrant group**: protect the data they share with a `std::mutex` in C++ or a `threading.Lock` in Python.
- **Python response callbacks**: a function passed to `add_done_callback()` runs **outside every group**. With a `MultiThreadedExecutor` it can overlap with any other callback, so protect the data it shares with a lock. In C++, instead, the lambda passed to `async_send_request()` runs in the group of the client.
- **Python `await`, even with one thread**: while the callback is suspended, other callbacks run and can change your variables. After each `await`, read them again. The same is true for `AsyncNode`.
- **Never hold the mutex while you wait** for a response. If another callback needs the same mutex to continue, you have built a new deadlock, and no executor can help you.

So put in the same group the callbacks that share data, and in separate groups those that wait.

## Which configuration should you use?

| Your node | Executor | Groups |
| :--- | :--- | :--- |
| All the callbacks are short | Single-threaded | Default |
| Calls a service, and can handle the response in a callback | Single-threaded | Default |
| Calls services in sequence, in C++ | Multi-threaded | One Mutually Exclusive group for the callback that waits |
| Calls services in sequence, in Python | Single-threaded, with `await` and a timeout | One Mutually Exclusive group for the callback that awaits |
| Calls services in sequence, in Python, on Lyrical only | `AsyncNode` | None |
| A slow callback must not delay a fast one, in C++ | Multi-threaded | One group each |
| The same callback must handle many requests in parallel | Multi-threaded | Reentrant, with mutexes |
| Heavy C++ node with many callbacks, on Jazzy or Lyrical | Try `EventsCBGExecutor` | The same groups as with the multi-threaded executor |

No executor of this table gives priority to a callback: if all the threads are busy, the heartbeat waits too. For a control loop that must not be late, put its group in a second executor with its own thread, using `add_callback_group()`. And on a real robot, let the motor driver stop by itself when the commands stop.

### Component containers

ROS 2 can also load many nodes in one process. Such a node is called a **component**, and the process that hosts it is a **component container**. It's the topic of the next tutorial, so skip this section if you don't use them yet.

With a component you don't write `main()`: the container chooses the executor, and the way to start it changes with the distribution. On Humble and Jazzy, each executor has its own executable, such as `component_container_mt` for the multi-threaded one. On Lyrical, the executor is an option: `component_container --executor-type multi-threaded`. The full table for the three distributions is in [ROS 2 Composable Nodes and Component Containers](/tutorials/ros2/ros2-node-composition-explained/#component-containers).

The groups, on the other hand, are in the code of the component, so the deadlock has two sides:

- A component that waits in the default group is blocked even in a multi-threaded container.
- A component with the right groups is still blocked in the default `component_container`, which has only one thread.

You don't know which container your users will choose, so in a component prefer [solution 1](#solution-1-dont-wait), which works in all of them.

## Troubleshooting

1. **The node freezes when it calls a service.** Look for a wait inside a callback: `future.get()`, `future.wait_for()`, `call()`, or an `await`. Then check the group of that callback and the group of the client. If you chose neither, they share the default one.

2. **I use a `MultiThreadedExecutor`, but the callbacks still run one at a time.** They are all in the default group. Create a group for the callbacks that must run in parallel.

3. **`Node '/my_node' has already been added to an executor`.** Your code calls `spin_until_future_complete()` or `spin_some()` on a node that is already spinning, usually from a callback. Handle the response in a callback ([solution 1](#solution-1-dont-wait)), or wait in a separate group ([solution 2](#solution-2-wait-in-a-separate-callback-group)).

4. **A callback is never called, in C++, after I put it in a group.** The group was a local variable of the constructor, and it was destroyed. Store it in a class member.

5. **The groups are right, but the node still freezes under load.** All the threads of the executor are occupied by callbacks that wait. Increase the number of threads (the second argument of the C++ constructor, the first of the Python one), or wait less.

6. **`Client.call() got an unexpected keyword argument 'timeout_sec'`, on Humble.** The timeout of `call()` exists only from Jazzy onward. Without it, `call()` can wait forever on every distribution. Use `call_async()` with a `threading.Event`, as in `check_and_wait()`.

7. **`StaticSingleThreadedExecutor` doesn't compile on Lyrical.** It was removed. Use `SingleThreadedExecutor`, or `EventsCBGExecutor` with one thread.

## Conclusion

The executor provides the threads, and the callback groups decide who can use them at the same time. A service call that waits inside a callback needs both a free thread and a free group to receive its response, and by default it has neither. That's why changing only the executor doesn't help, and why Python's `await`, which frees the thread but not the group, can freeze a node forever.

In practice: handle the response in a callback whenever you can. When you must wait, give the callback that waits its own Mutually Exclusive group, a timeout and, unless you use `await`, a second thread. And if your robot already runs Lyrical, `AsyncNode` makes most of these rules unnecessary in Python.

## Test your knowledge

**1. A C++ node uses a `MultiThreadedExecutor` with 8 threads, and never creates a callback group. How many of its callbacks can run at the same time?**

- a) 8
- b) 1
- c) One per timer and subscription
- d) 2, one for the timers and one for the subscriptions

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) 1</strong><br>
All the callbacks are in the default group of the node, which is Mutually Exclusive. More threads are useful only when the callbacks are in different groups, or in a Reentrant one.
</details>

---

**2. A timer callback sends a service request and waits for the future. What is needed to receive the response?**

- a) Only a multi-threaded executor
- b) Only a separate callback group
- c) Both a second thread and a group that lets the response run
- d) A call to `spin_until_future_complete()` in the callback

<details>
<summary>Show correct answer</summary>
<br>
<strong>c) Both a second thread and a group that lets the response run</strong><br>
The waiting callback occupies its thread and its group. With only one of the two ingredients, the wait ends with a timeout.
</details>

---

**3. A Python `async def` timer callback awaits `client.call_async()`. The timer and the client are in the default group. What happens?**

- a) It works, because `await` releases the thread
- b) It works only with a `MultiThreadedExecutor`
- c) The callback never completes, and the other callbacks of the group stop too
- d) `rclpy` raises an exception

<details>
<summary>Show correct answer</summary>
<br>
<strong>c) The callback never completes, and the other callbacks of the group stop too</strong><br>
<code>await</code> releases the thread, but the group stays busy until the callback ends. Put the timer, or the client, in another group: then one thread is enough.
</details>

---

**4. Which solution works with every executor and every callback group?**

- a) Waiting with a timeout
- b) Handling the response in a callback, without waiting
- c) A Reentrant group
- d) The blocking `call()` in Python

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) Handling the response in a callback, without waiting</strong><br>
No callback blocks, so the executor is always free to receive the response. A timeout only limits the damage of a deadlock.
</details>

---

**5. Two callbacks modify the same variable, and the node runs in a `MultiThreadedExecutor`. Which configuration doesn't need a mutex?**

- a) The two callbacks in the same Mutually Exclusive group
- b) The two callbacks in the same Reentrant group
- c) Each callback in its own Mutually Exclusive group
- d) None: a mutex is always necessary

<details>
<summary>Show correct answer</summary>
<br>
<strong>a) The two callbacks in the same Mutually Exclusive group</strong><br>
The executor never runs two callbacks of that group at the same time, as long as they are not Python response callbacks, which run outside every group. In the other two cases they can overlap.
</details>

---

**6. Your robots run Humble, Jazzy and Lyrical, and the same Python node must run on all of them. Which tool can you use?**

- a) `AsyncNode`
- b) `EventsExecutor`
- c) `client.call()` with `timeout_sec`
- d) `SingleThreadedExecutor`, with `await` and a separate group

<details>
<summary>Show correct answer</summary>
<br>
<strong>d) <code>SingleThreadedExecutor</code>, with <code>await</code> and a separate group</strong><br>
<code>AsyncNode</code> exists only on Lyrical, while <code>EventsExecutor</code> and the timeout of <code>call()</code> are not available on Humble.
</details>

---

## What's next

Now you know who runs your callbacks, and when. The next tutorial of this series puts many nodes in the same process, where the container chooses the executor for you: [ROS 2 Composable Nodes and Component Containers](/tutorials/ros2/ros2-node-composition-explained/).

**Happy robotics programming!** :robot:
