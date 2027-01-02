---
title: "ROS 2 Executors and Callback Groups: Avoid Deadlocks"
last_modified_at: 2027-01-02 12:00:00 +01:00
date: 2027-01-02 12:00:00 +01:00
short_title: "ROS 2 Executors and Callback Groups"
description: "Call a ROS 2 service from a callback without deadlocks: executors, callback groups and AsyncNode in C++ and Python, on Humble, Jazzy and Lyrical."
excerpt: "Why a service call inside a callback freezes your node, and how executors, callback groups and AsyncNode fix it, on Humble, Jazzy and Lyrical."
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

The concepts, and the behavior of every example, are the same on the three distributions. The tools around them are not, and many answers that you find online are valid only for one of them. Keep this table at hand:

| | Humble | Jazzy | Lyrical |
| :--- | :--- | :--- | :--- |
| `SingleThreadedExecutor`, `MultiThreadedExecutor` (C++ and Python) | Yes | Yes | Yes |
| `StaticSingleThreadedExecutor` (C++) | Yes | Yes | **Removed** |
| `EventsCBGExecutor` (C++) | No | Yes, in updated installations | Yes |
| `EventsExecutor` in `rclpy.experimental` (Python) | No | Yes | Yes |
| `AsyncNode` in `rclpy.experimental` (Python) | No | No | **Yes, new** |
| Blocking Python `client.call()` with no response | Waits forever: there is no timeout argument | `timeout_sec`: returns `None` | `timeout_sec`: raises `TimeoutError` |
| QoS argument of the C++ `create_client()` | `rmw_qos_profile_t` | `rclcpp::QoS`, or the old `rmw_qos_profile_t` | `rclcpp::QoS` only |
| Choosing the executor of a component container | One executable per executor | One executable per executor | `component_container --executor-type` |

The QoS row matters when you put a client in a callback group in C++, because the group is the argument after the QoS:

```cpp
// Humble
client_ = create_client<Trigger>("check_sensor", rmw_qos_profile_services_default, group_);
// Jazzy and Lyrical
client_ = create_client<Trigger>("check_sensor", rclcpp::ServicesQoS(), group_);
```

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

One thread means one callback at a time. While a callback runs, every other callback of the node waits, even a 10 Hz timer that should never be late. Click on the diagram below to expand it:

{% include figure popup=true image_path="/assets/images/tutorials/ros2_executors_callback_groups/executor-threads.svg" alt="Animated timeline of the callbacks of a node. With a SingleThreadedExecutor, one thread runs the heartbeat, a slow image callback, the heartbeat again, the odometry and a response, one after the other, and the second heartbeat waits for the slow image callback. With a MultiThreadedExecutor and callbacks in different groups, one thread runs the heartbeat at regular intervals, a second thread runs the slow image callback, and a third thread runs the odometry and the response." caption="With one thread, a slow callback delays all the others. With more threads, callbacks of different groups run in parallel." %}

### The executors you can choose

- **`SingleThreadedExecutor`**: the default one. Callbacks never overlap, so you don't need any mutex between them. If all your callbacks are short, it's all you need.
- **`MultiThreadedExecutor`**: a pool of threads, by default one per CPU core. It *can* run callbacks in parallel, but only if their callback groups allow it, as we see in the next section.
- **`EventsCBGExecutor`** (C++, Jazzy and Lyrical): the other two executors check all the entities of the node every time they wake up, while this one receives an event only from those that are ready. According to the [Lyrical release notes](https://docs.ros.org/en/lyrical/Releases/Release-Lyrical-Luth.html){:target="_blank"}, it uses 10% to 15% less CPU. By default it's multi-threaded, and follows the same rules for the callback groups. Pass `1` as the number of threads for a single-threaded one: `rclcpp::executors::EventsCBGExecutor executor(rclcpp::ExecutorOptions(), 1);` One caveat from the [official documentation](https://docs.ros.org/en/lyrical/ROS-Framework/client-libraries/About-Executors/About-Executors.html){:target="_blank"}: its queue has no size limit, so it can keep growing if the node is overloaded.
- **`StaticSingleThreadedExecutor`** (C++, Humble and Jazzy): a single-threaded executor that reduces the cost of scanning the node. Lyrical removed it, so don't use it in new code.

In Python, `rclpy` has the first two, and, on Jazzy and Lyrical, an experimental single-threaded `EventsExecutor`.

> :warning: **Python threads are not parallel computing**: the GIL (Global Interpreter Lock) lets only one thread at a time run Python code. A Python `MultiThreadedExecutor` helps when callbacks **wait** (for a response, a file, the network), not when they compute. For heavy work, use C++ or a separate process.

## Callback groups

Every timer, subscription, service and client belongs to a **callback group**. There are two types:

- **Mutually Exclusive**: only one callback of the group runs at a time. The others wait, even if the executor has free threads.
- **Reentrant**: no limits. The callbacks of the group can run in parallel, and even the same callback can overlap with itself.

Callbacks of **different** groups can always run in parallel, if the executor has enough threads.

If you don't choose a group, the callback goes in the **default callback group** of the node, which is **Mutually Exclusive**. This is the detail that catches everybody: with a `MultiThreadedExecutor` and no explicit groups, all the callbacks of a node are in the same Mutually Exclusive group, so they still run one at a time. You have twelve threads, and eleven do nothing.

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

    // Only the timer that calls the service goes in the chosen group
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
- **`check_and_wait()`** blocks its thread with `future.wait_for(3s)`. Always use a timeout: with `future.get()` alone, a deadlock lasts forever. After a timeout, `remove_pending_request()` forgets the request, otherwise the client would keep it in memory.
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

        # Only the timer that calls the service goes in the chosen group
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

`check_and_wait()` uses `call_async()` and a `threading.Event` instead of the blocking `call()`, because on Humble `call()` has no timeout. On Jazzy and Lyrical, `self._client.call(Trigger.Request(), timeout_sec=3.0)` does the same job.

### Building

Add `<depend>std_srvs</depend>` to the `package.xml` of both packages, if it's not there yet. Then add these lines to `~/ros2_ws/src/my_cpp_pkg/CMakeLists.txt`, before the `if(BUILD_TESTING)` block. They include `robot_ready`, which we write later in this tutorial:

```cmake
find_package(std_srvs REQUIRED)

add_executable(sensor_supervisor src/sensor_supervisor.cpp)
target_link_libraries(sensor_supervisor ${rclcpp_TARGETS} ${std_srvs_TARGETS})

add_executable(robot_ready src/robot_ready.cpp)
target_link_libraries(robot_ready ${rclcpp_TARGETS} ${std_srvs_TARGETS})

install(TARGETS
  sensor_supervisor
  robot_ready
  DESTINATION lib/${PROJECT_NAME})
```

And these entry points to `~/ros2_ws/src/my_py_pkg/setup.py`:

```python
            'slow_sensor = my_py_pkg.slow_sensor:main',
            'sensor_supervisor = my_py_pkg.sensor_supervisor:main',
            'robot_ready = my_py_pkg.robot_ready:main',
            'sensor_supervisor_async = my_py_pkg.sensor_supervisor_async:main',  # Lyrical only
```

Create the two `robot_ready` files from the [section below](#answering-a-service-later), then build:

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

### The deadlock

In a second terminal, start the supervisor with its default parameters: single-threaded executor, default group, and a callback that waits.

```bash
source ~/ros2_ws/install/setup.bash
ros2 run my_cpp_pkg sensor_supervisor
```

```bash
[INFO] [1798895095.633766512] [sensor_supervisor]: Checking the sensor, and waiting
[ERROR] [1798895098.634127055] [sensor_supervisor]: No response after 3 s
[WARN] [1798895098.634264290] [sensor_supervisor]: Heartbeat was blocked for 3.1 s
```

The service answers in 1 second, but the supervisor never gets the response. The response is a callback too: somebody must take it from the middleware and complete the future. That's the job of the executor, and its only thread is inside `check_and_wait()`, waiting for that same future. Meanwhile, the heartbeat is dead for 3 seconds. On a real robot, those could be 3 seconds without motor commands.

### More threads are not enough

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

The price is that the logic is split in two functions. And since nobody waits, nobody notices if the response never comes: if the server can die, add a timer that checks for late responses.

### Solution 2: wait in a separate group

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

### All the combinations

I ran every combination on Humble, Jazzy and Lyrical, and the results are the same on the three distributions:

| In the timer callback | Group of the timer | Single-threaded | Multi-threaded |
| :--- | :--- | :--- | :--- |
| Wait for the response | Default | :x: Timeout | :x: Timeout |
| Wait for the response | Separate | :x: Timeout | :white_check_mark: Works |
| Wait for the response (C++) | Reentrant | :x: Timeout | :white_check_mark: Works |
| `await` (Python) | Default | :x: Blocked forever | :x: Blocked forever |
| `await` (Python) | Separate | :white_check_mark: Works | :white_check_mark: Works |
| Response in a callback | Any | :white_check_mark: Works | :white_check_mark: Works |

In C++, `EventsCBGExecutor` with its default threads gives the results of the multi-threaded column. And this is what happens to the heartbeat in the meantime:

{% include figure popup=true image_path="/assets/images/tutorials/ros2_executors_callback_groups/call-from-callback-timeline.svg" alt="Animated timelines of four configurations, with the 10 Hz heartbeat and a service call whose response arrives after 1 second. Waiting in the default group: the heartbeat stops for 3 seconds, until the timeout, and the response can't run. Python await in the default group: the callback never completes and the heartbeat never comes back. Response in a callback: the heartbeat never stops, and the response is processed after 1 second. Waiting in a separate group with a MultiThreadedExecutor: the heartbeat never stops, and the response is processed after 1 second." caption="The same service call in four configurations: in the first two, the response arrives, but no thread is allowed to process it." %}

> :warning: **Warning**: don't call `spin_until_future_complete()` inside a callback to solve the problem. In C++ it throws `Node '/my_node' has already been added to an executor`, because the node is already spinning.

## Answering a service later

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

Nothing waits here, so `rclcpp::spin()` and the default group are enough. If you take this road, be sure that every path of the code sends a response, as the `service_is_ready()` check does when there is no sensor service. A forgotten `send_response()` is a client that waits forever.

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

Here it's the client that goes in its own group, but the rule is the same: the callback that awaits and its client don't share a Mutually Exclusive group. Try it while `slow_sensor` is running:

```bash
ros2 run my_cpp_pkg robot_ready   # or: ros2 run my_py_pkg robot_ready
```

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

```bash
ros2 run my_py_pkg sensor_supervisor_async
```

```bash
[INFO] [1798895144.535231386] [sensor_supervisor]: Checking the sensor, with AsyncNode
[INFO] [1798895145.537648970] [sensor_supervisor]: Response: sensor OK
```

Why is it useful?

- **The deadlock of this tutorial disappears.** You write `response = await client.call(request)` in any callback, and it works. There is no group to remember, and the heartbeat continues during the wait.
- **Timeouts are easy.** An `await` in a normal node has no timeout: if the server dies, the callback waits forever. Here `asyncio.timeout(3.0)` is enough. I stopped `slow_sensor`, and the node logged `No response after 3 s`, then tried again at the next check.
- **It works with the `asyncio` libraries.** Web servers, HTTP and MQTT clients, and database drivers can run in the same event loop as your node, without threads and locks. Think of a node that connects a robot to a web dashboard.
- **It uses less CPU.** I measured a node with a 200 Hz timer that does nothing, on my laptop with Lyrical:

  | Python executor | CPU of one core |
  | :--- | :--- |
  | `SingleThreadedExecutor` | 9.5% |
  | `MultiThreadedExecutor` | 12.2% |
  | `EventsExecutor` (experimental) | 2.8% |
  | `AsyncNode` (experimental) | 2.9% |

The event loop has one thread, so the old rule is still valid: a callback that **blocks**, with `time.sleep()` or a long computation, stops the whole node. Use `await self.get_clock().sleep()` to wait, which also follows the simulation time, and `await asyncio.to_thread(function)` for a blocking function. The [official AsyncNode tutorial](https://docs.ros.org/en/lyrical/ROS-Framework/nodes/Working-with-nodes/Writing-An-Async-Node-With-Asyncio-Python.html){:target="_blank"} shows more examples.

Should you use it? For a new Python node on Lyrical that calls services or talks to the network, it's worth trying. If your node must also run on Jazzy or Humble, or uses actions, stay with `Node` and the groups.

## Shared data: when you need a mutex

With a single-threaded executor, two callbacks never run together, and your member variables are safe. As soon as callbacks can run in parallel, they are not:

- **Callbacks in the same Mutually Exclusive group**: safe with any executor. The group works like a mutex, and the executor manages it for you.
- **Callbacks in different groups, or in a Reentrant group**: protect the data they share with a `std::mutex` in C++ or a `threading.Lock` in Python.
- **Never hold the mutex while you wait** for a response. If another callback needs the same mutex to continue, you have built a new deadlock, and no executor can help you.

So put in the same group the callbacks that share data, and in separate groups those that wait. A Reentrant group really overlaps: with a 100 ms timer whose callback takes 350 ms, I counted four copies of the same callback running together, in both C++ and Python. With a Mutually Exclusive group, always one.

## Which configuration should you use?

| Your node | Executor | Groups |
| :--- | :--- | :--- |
| All the callbacks are short | Single-threaded | Default |
| Calls a service, and can handle the response in a callback | Single-threaded | Default |
| Calls services in sequence, in C++ | Multi-threaded | One Mutually Exclusive group for the callback that waits |
| Calls services in sequence, in Python | Single-threaded, with `await` | One Mutually Exclusive group for the callback that awaits |
| The same, on Lyrical only | `AsyncNode` | None |
| A slow callback must not delay a fast one, in C++ | Multi-threaded | One group each |
| The same callback must handle many requests in parallel | Multi-threaded | Reentrant, with mutexes |
| Heavy C++ node with many callbacks, on Jazzy or Lyrical | Try `EventsCBGExecutor` | As above |

### Component containers

If your node is a component, you don't write `main()`, and the container chooses the executor. This is one of the biggest differences between the distributions:

| Executor | Humble and Jazzy | Lyrical |
| :--- | :--- | :--- |
| Single-threaded | `component_container` | `component_container` |
| Multi-threaded | `component_container_mt` | `component_container --executor-type multi-threaded` |
| One executor per component | `component_container_isolated` | `component_container --isolated` |
| Events | Jazzy only: `component_container_events_cbg` | `component_container --executor-type events-cbg` |

On Lyrical, the old executables still work, but print a deprecation warning: they will be removed in the next distribution. Be careful with the opposite case: on Jazzy, `component_container` **silently ignores** `--executor-type`, so you get a single-threaded executor and no error. The groups, instead, are in the code of your component: loading a node that waits in a multi-threaded container doesn't fix its deadlock. More in [ROS 2 Composable Nodes and Component Containers](/tutorials/ros2/ros2-node-composition-explained/).

## Troubleshooting

1. **The node freezes when it calls a service.** Look for a wait inside a callback: `future.get()`, `future.wait_for()`, `call()`, or an `await`. Then check the group of that callback and the group of the client. If you chose neither, they share the default one.

2. **I use a `MultiThreadedExecutor`, but the callbacks still run one at a time.** They are all in the default group. Create a group for the callbacks that must run in parallel.

3. **`Node '/my_node' has already been added to an executor`.** Your code calls `spin_until_future_complete()` or `spin_some()` on a node that is already spinning, usually from a callback. Use one of the two solutions above.

4. **A callback is never called, in C++, after I put it in a group.** The group was a local variable of the constructor, and it was destroyed. Store it in a class member.

5. **The groups are right, but the node still freezes under load.** All the threads of the executor are occupied by callbacks that wait. Increase the number of threads, the second argument of the C++ constructor and the first of the Python one, or wait less.

6. **The Python node hangs on Humble, but not on Jazzy.** `client.call()` has no timeout on Humble. Use `call_async()` with a `threading.Event`, as in `check_and_wait()`.

7. **`StaticSingleThreadedExecutor` doesn't compile on Lyrical.** It was removed. Use `SingleThreadedExecutor`, or `EventsCBGExecutor` with one thread.

## Conclusion

The executor provides the threads, and the callback groups decide who can use them at the same time. A service call that waits inside a callback needs both a free thread and a free group to receive its response, and by default it has neither. That's why changing only the executor doesn't help, and why Python's `await`, which frees the thread but not the group, can freeze a node forever.

In practice: handle the response in a callback whenever you can. When you must wait, give the callback that waits its own Mutually Exclusive group, a second thread in C++, and a timeout. And if your robot already runs Lyrical, `AsyncNode` makes most of these rules unnecessary in Python.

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
The executor never runs two callbacks of that group at the same time. In the other two cases they can overlap.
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
