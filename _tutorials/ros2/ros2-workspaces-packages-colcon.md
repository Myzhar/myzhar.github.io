---
title: "ROS 2 Workspaces, Packages and colcon Explained"
date: 2026-12-06 23:20:08 +01:00
last_modified_at: 2026-12-19 00:38:59 +01:00
short_title: "ROS 2 Workspaces and colcon"
description: "ROS 2 workspaces, packages and colcon explained: underlay and overlay, sourcing, package.xml, rosdep, and how to fix the \"Package not found\" error."
excerpt: "Create ROS 2 packages in C++ and Python, build them with colcon, understand underlay and overlay workspaces, and fix the \"Package not found\" error for good."
author: "Walter Lucetti"
index: 1055
header:
  overlay_color: "#000"
  overlay_filter: "0.5"
  overlay_image: /assets/images/ros2/ros2-workspaces-packages-colcon.jpg
  overlay_flip: true
  teaser: /assets/images/ros2/ros2-workspaces-packages-colcon.jpg
  og_image_alt: "ROS 2 logo above the title ROS 2 Workspaces, Packages and colcon Explained in glowing green, with a workspace tree and overlay layers"
  actions:
    - label: "<i class='fas fa-globe'></i> Official ROS 2 Website"
      url: "https://www.ros.org/"
      target: _blank
    - label: "<i class='fas fa-book'></i> colcon Documentation"
      url: "https://colcon.readthedocs.io/en/released/"
      target: _blank
layout: single
classes: single
categories:
  - "Tutorials"
tags:
  - "ROS 2"
  - "C++"
  - "Workspaces & Packages"
---

## Introduction

If you have followed this series from the beginning, you have already met a ROS 2 package twice. In [Install ROS 2 on Ubuntu: Jazzy, Lyrical and Humble](/tutorials/ros2/installing-ros2/) we created an empty workspace with `colcon build`, and in [Starting ROS 2 Nodes](/tutorials/ros2/starting-ros2-nodes/) we created a small package just to host a launch file. Both times I asked you to type a few commands and trust me, and I promised a dedicated tutorial on packages. This is that tutorial.

There is a good reason to stop and look at these concepts properly. The error message I see most often from people who are new to ROS 2 is not a crash or a compiler error, it is this one:

```bash
$ ros2 run my_pkg my_node
Package 'my_pkg' not found
```

The package is right there in `src`, it was built a minute ago, and yet ROS 2 says it does not exist. Once you understand what a **workspace** is, how **colcon**, the ROS 2 build tool, turns the source code in it into something you can run, and what **sourcing** really does, this error stops being a mystery and becomes a ten-second fix.

By the end of this tutorial you will be able to:

- Explain the structure of a ROS 2 workspace and what each folder is for.
- Understand **underlay** and **overlay** workspaces, and why the order you source them in matters.
- Create a C++ package and a Python package with `ros2 pkg create`, and read every file it generates.
- Declare dependencies in `package.xml` and install them with `rosdep`.
- Build with `colcon` using the options you will need every day.
- Diagnose "Package not found" and "No executable found" in seconds.

## Prerequisites

1. **ROS 2 installed**, follow my [Installing ROS 2](/tutorials/ros2/installing-ros2/) tutorial if needed. Every command in this tutorial was tested on **Jazzy** and **Lyrical**; where the two distributions behave differently, I point it out.
2. **Familiarity with ROS 2 nodes**, review [Starting ROS 2 Nodes](/tutorials/ros2/starting-ros2-nodes/).
3. **Basic Linux terminal skills**: `cd`, `ls`, editing a text file, and the idea of an environment variable.

## What is a ROS 2 workspace

A **workspace** is simply a folder that contains ROS 2 packages, plus the folders that `colcon` creates when it builds them. There is nothing magic about its name or location: `~/ros2_ws` is a convention, and you can have as many workspaces as you want.

If you followed the installation tutorial, you already have one. After adding two packages and building them (we will do it in a moment), it looks like this:

```bash
~/ros2_ws
├── src
│   ├── my_cpp_pkg
│   └── my_py_pkg
├── build
│   ├── COLCON_IGNORE
│   ├── my_cpp_pkg
│   └── my_py_pkg
├── install
│   ├── COLCON_IGNORE
│   ├── local_setup.bash
│   ├── setup.bash
│   ├── my_cpp_pkg
│   ├── my_py_pkg
│   └── [...]
└── log
    ├── COLCON_IGNORE
    ├── latest -> build_2026-12-06_20-05-45
    └── [...]
```

Each of the four folders has a precise role:

| Folder    | Who creates it | What it contains                                                                                                                                                     |
| --------- | -------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `src`     | **You**        | The source code of your packages: your own code, or repositories cloned with `git`. This is the only folder you edit and the only one you put under version control. |
| `build`   | `colcon`       | Intermediate build files: CMake caches, object files, Python build artifacts. One subfolder per package.                                                             |
| `install` | `colcon`       | The result of the build: executables, libraries, launch files, configuration files, and the `setup.bash` scripts you source. This is what ROS 2 uses at run time.    |
| `log`     | `colcon`       | The logs of every `colcon` invocation. When a build fails and the terminal output scrolled away, the full compiler output is here.                                   |

> :pushpin: **Note**: `build`, `install` and `log` are generated and can be deleted at any time with `rm -rf build install log`. The next `colcon build` recreates them from `src`. This "clean build" is the first thing to try when a build behaves strangely, for example after renaming a package or moving it between workspaces.

The `COLCON_IGNORE` files are markers: colcon never looks for packages inside a folder that contains one, so it does not mistake its own output for source code.

## Underlay and overlay

Here comes the most important concept of the tutorial. ROS 2 does not use a single global location for packages. Instead, packages live in a **stack of workspaces**, and you build the stack yourself by **sourcing** setup scripts, one layer at a time.

- The **underlay** is the workspace you build *on top of*. The most common underlay is the ROS 2 distribution itself, installed with `apt` in `/opt/ros/jazzy`. It contains `rclcpp`, `rclpy`, `std_msgs`, `turtlesim`, and hundreds of other packages.
- The **overlay** is your workspace, `~/ros2_ws`. It contains your packages, which depend on packages from the underlay.

Click on the diagram below to expand it:

{% include figure popup=true image_path="/assets/images/tutorials/ros2_workspaces_colcon/underlay-overlay.svg" alt="Diagram of a ROS 2 overlay workspace in ~/ros2_ws/install stacked on top of the /opt/ros/jazzy underlay. The overlay copy of turtlesim shadows the copy in the underlay. Workspaces are sourced from the bottom up, and packages are looked up from the top down." caption="Workspaces are sourced from the bottom up, and packages are looked up from the top down: the first match wins." %}

Two rules follow from this picture:

1. **You source from the bottom up.** First the underlay, then the overlay. The overlay needs the underlay to be already in the environment, because your packages depend on it.
2. **ROS 2 looks for packages from the top down, and the first match wins.** If a package with the same name exists in both layers, the overlay version **shadows** the underlay version.

A stack can have more than two layers. For example, you can have the distribution in `/opt/ros/jazzy`, a workspace with third-party drivers that you rarely rebuild, and on top of it a workspace with the code you are actively developing. Each workspace is an overlay for the one below and an underlay for the one above.

### What sourcing really does

"Sourcing" a workspace means running its setup script inside your current shell with the `source` command. The script does not start anything; it only sets **environment variables** that tell ROS 2 tools where to find packages. The most important ones are:

| Variable             | Used by                                                                                             |
| -------------------- | --------------------------------------------------------------------------------------------------- |
| `AMENT_PREFIX_PATH`  | `ros2 run`, `ros2 launch`, `ros2 pkg`: the list of install prefixes searched for packages, in order |
| `CMAKE_PREFIX_PATH`  | CMake, to find the C++ packages installed in your overlays when building other packages             |
| `PYTHONPATH`         | Python, to import modules such as `rclpy` or your own packages                                      |
| `COLCON_PREFIX_PATH` | colcon, to know which workspaces are already part of the environment                                |

You can see the effect yourself. After sourcing both layers of the example above:

```bash
$ echo $AMENT_PREFIX_PATH
/home/walter/ros2_ws/install/my_py_pkg:/home/walter/ros2_ws/install/my_cpp_pkg:/opt/ros/jazzy
```

The overlay packages come first, so they win. This is exactly the "first match wins" rule from the diagram.

> :bulb: **TIP**: `ros2 pkg prefix <package_name>` tells you which layer a package is resolved from. It is the fastest way to check whether you are running your own copy of a package or the one installed with `apt`:
>
> ```bash
> $ ros2 pkg prefix my_cpp_pkg
> /home/walter/ros2_ws/install/my_cpp_pkg
> $ ros2 pkg prefix rclcpp
> /opt/ros/jazzy
> ```

Environment variables only live in the shell where they were set. **Every new terminal starts without any workspace sourced**, which is the root cause of most "Package not found" errors. That's why in the installation tutorial we created the `~/.ros2_config.bash` script and sourced it from `~/.bashrc`: every new terminal automatically sources `/opt/ros/<distro>/setup.bash` and then `~/ros2_ws/install/local_setup.bash`.

### `setup.bash` or `local_setup.bash`?

Every workspace's `install` folder contains two scripts, and the difference matters:

- **`local_setup.bash`** adds **only this workspace** to the environment. It assumes the underlays are already sourced.
- **`setup.bash`** first sources **the underlays that were sourced when the workspace was built**, then this workspace's `local_setup.bash`. If you open it, you will find the underlay path written in it:

  ```bash
  COLCON_CURRENT_PREFIX="/opt/ros/jazzy"
  _colcon_prefix_chain_bash_source_script "$COLCON_CURRENT_PREFIX/local_setup.bash"
  ```

So these two sequences produce the same environment:

```bash
# Option 1: explicit, one layer at a time
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/local_setup.bash

# Option 2: the overlay brings its underlay with it
source ~/ros2_ws/install/setup.bash
```

Sourcing only `local_setup.bash` in a terminal where nothing has been sourced yet does not work, because the underlay is missing. You don't even get to the "Package not found" message:

```bash
$ source ~/ros2_ws/install/local_setup.bash
$ ros2 run my_py_pkg hello_node
bash: ros2: command not found
```

I prefer Option 1 in my `~/.bashrc` configuration because it is explicit: I can see at a glance which distribution and which workspace are active.

> :pushpin: **Note**: the underlay chain of `setup.bash` is fixed **at build time**. If you build a workspace with Jazzy sourced, its `setup.bash` brings Jazzy back every time, even in a terminal where you sourced Lyrical before. Never mix distributions in the same workspace; if you switch distribution, delete `build`, `install` and `log`, and rebuild.

### Shadowing a package from the underlay

Shadowing is a feature, not an accident: it lets you clone the source code of a package that is installed with `apt`, fix a bug or add a feature, and use your version without uninstalling anything. When the package you shadow lives in `/opt/ros/<distro>`, colcon warns you about the risk:

```bash
$ colcon build
[0.229s] WARNING:colcon.colcon_core.package_selection:Some selected packages are already built in one or more underlay workspaces:
	'turtlesim' is in: /opt/ros/jazzy
If a package in a merged underlay workspace is overridden and it installs headers, then all packages in the overlay must sort their include directories by workspace order. Failure to do so may result in build failures or undefined behavior at run time.
If the overridden package is used by another package in any underlay, then the overriding package in the overlay must be API and ABI compatible or undefined behavior at run time may occur.

If you understand the risks and want to override a package anyways, add the following to the command line:
	--allow-overriding turtlesim
```

The important sentence is the one that starts with "If the overridden package is used by another package". Other packages in `/opt/ros/jazzy` were compiled against the original version of the package. If your copy changes its API or ABI (a function signature, the layout of a class), those packages can crash at run time. Keeping the API and ABI unchanged avoids crashes, but the other packages still get your new behavior, so test them too. When you are sure, confirm your intent with `--allow-overriding turtlesim`.

## What is a ROS 2 package

A **package** is the unit of organization of ROS 2 code. It is a folder that contains a **`package.xml`** manifest and the files needed to build and install the code: a `CMakeLists.txt` for C++ packages, a `setup.py` for Python packages. A package can contain nodes, libraries, message definitions, launch files, configuration files, or any combination of them.

The **package name** is the `<name>` tag in `package.xml`, not the name of the folder. The two are normally identical, and you should keep them identical, but if they differ, `ros2 run` and every other tool uses the name in `package.xml`.

### Build types

The `build_type` declared in `package.xml` tells colcon how to build the package. You will meet three of them:

| Build type     | Language                              | Build files                              | Use it for                                                 |
| -------------- | ------------------------------------- | ---------------------------------------- | ---------------------------------------------------------- |
| `ament_cmake`  | C++ (also C, and message definitions) | `CMakeLists.txt` + `package.xml`         | C++ nodes and libraries, and packages of custom interfaces |
| `ament_python` | Python                                | `setup.py` + `setup.cfg` + `package.xml` | Pure Python nodes                                          |
| `cmake`        | Any                                   | `CMakeLists.txt` + `package.xml`         | Plain CMake projects that are not ROS 2 specific           |

> :pushpin: **Note**: a package that contains custom messages, services or actions must be an `ament_cmake` package, even if all your nodes are written in Python. Interface generation is driven by CMake. We will see this in detail in a future tutorial of this series dedicated to custom interfaces.

## Creating your first packages

Packages always live in the `src` folder of a workspace. `ros2 pkg create` generates a new package with all the boilerplate, so you never have to write it by hand.

### A C++ package

```bash
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_cmake --license Apache-2.0 \
  --dependencies rclcpp std_msgs --node-name hello_node my_cpp_pkg
```

The options:

- `--build-type ament_cmake` selects a C++ package.
- `--license Apache-2.0` fills in the license field and adds a `LICENSE` file. Without it, you get a `TODO` placeholder and a warning.
- `--dependencies rclcpp std_msgs` adds the dependencies to both `package.xml` and `CMakeLists.txt`.
- `--node-name hello_node` creates a "hello world" source file and the CMake rules to build and install it.

The generated package:

```bash
my_cpp_pkg
├── CMakeLists.txt
├── include
│   └── my_cpp_pkg
├── LICENSE
├── package.xml
└── src
    └── hello_node.cpp
```

`include/my_cpp_pkg` is where public headers go if the package exports a library; it is empty for now. The interesting file is `CMakeLists.txt`. This is what Jazzy generates, with the test section removed for brevity:

```cmake
cmake_minimum_required(VERSION 3.8)
project(my_cpp_pkg)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)

add_executable(hello_node src/hello_node.cpp)
target_include_directories(hello_node PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include/${PROJECT_NAME}>)
target_compile_features(hello_node PUBLIC c_std_99 cxx_std_17)  # Require C99 and C++17
ament_target_dependencies(
  hello_node
  "rclcpp"
  "std_msgs"
)

install(TARGETS hello_node
  DESTINATION lib/${PROJECT_NAME})

ament_package()
```

Reading it from top to bottom:

- `find_package()` locates each dependency in the sourced workspaces: CMake searches the prefixes that sourcing added to the environment, such as `/opt/ros/jazzy` (found through `PATH`) and your overlays (listed in `CMAKE_PREFIX_PATH`). This is why the underlay must be sourced before building.
- `add_executable()` compiles `hello_node.cpp` into an executable.
- `ament_target_dependencies()` links the executable to `rclcpp` and `std_msgs`.
- `install(TARGETS ... DESTINATION lib/${PROJECT_NAME})` copies the executable into `install/my_cpp_pkg/lib/my_cpp_pkg/`. **This line is what makes `ros2 run` able to find the executable.** Forget it, and the build succeeds but `ros2 run` answers "No executable found".
- `ament_package()` must be the last call; it generates the files that register the package in the ament index, the database that `ros2 run` and `ros2 pkg` query.

> :pushpin: **Note for Lyrical users**: the template generated by Lyrical is more modern. It requires CMake 3.20 and C++20, and it links dependencies with standard CMake targets instead of `ament_target_dependencies()`, which is deprecated upstream and kept in Lyrical only for compatibility with older packages:
>
> ```cmake
> target_compile_features(hello_node PUBLIC c_std_17 cxx_std_20)  # Require C17 and C++20
> target_link_libraries(
>   hello_node
>   ${rclcpp_TARGETS}
>   ${std_msgs_TARGETS}
> )
> ```
>
> The `target_link_libraries()` form also works on Jazzy, so if you want code that builds on both distributions, use it everywhere.

### A Python package

```bash
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python --license Apache-2.0 \
  --dependencies rclpy std_msgs --node-name hello_node my_py_pkg
```

The structure of a Python package is quite different:

```bash
my_py_pkg
├── LICENSE
├── my_py_pkg
│   ├── __init__.py
│   └── hello_node.py
├── package.xml
├── resource
│   └── my_py_pkg
├── setup.cfg
├── setup.py
└── test
    ├── test_copyright.py
    ├── test_flake8.py
    └── test_pep257.py
```

- The inner `my_py_pkg` folder is a regular Python module, with the same name as the package. Your node code goes here.
- `resource/my_py_pkg` is an empty marker file that registers the package in the ament index.
- `test` contains the default linters, run by `colcon test`.
- `setup.cfg` tells setuptools to install the executables in `lib/my_py_pkg`, where `ros2 run` looks for them.

The key file is `setup.py`:

```python
from setuptools import find_packages, setup

package_name = 'my_py_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='walter',
    maintainer_email='walter@todo.todo',
    description='TODO: Package description',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'hello_node = my_py_pkg.hello_node:main'
        ],
    },
)
```

Two sections deserve your attention:

- **`entry_points`** is the Python equivalent of the `install(TARGETS ...)` line in CMake. Each entry creates an executable; this one, `hello_node`, calls the `main()` function of `my_py_pkg/hello_node.py`. Every new node you write needs a new line here, otherwise `ros2 run` answers "No executable found".
- **`data_files`** lists the non-Python files to install. This is where you add launch files and configuration files, exactly as we did in [Starting ROS 2 Nodes](/tutorials/ros2/starting-ros2-nodes/) for the `launch` folder.

> :pushpin: **Note for Lyrical users**: Lyrical also adds an empty `py.typed` marker in the module folder, `package_data={'': ['py.typed']}` in `setup.py`, and two more linters (`mypy` and `xmllint`) to the `test` folder. Nothing changes in the way you build and run the package.

### The `package.xml` manifest

Both packages have a `package.xml`. This is the C++ one:

```xml
<?xml version="1.0"?>
<?xml-model href="http://download.ros.org/schema/package_format3.xsd" schematypens="http://www.w3.org/2001/XMLSchema"?>
<package format="3">
  <name>my_cpp_pkg</name>
  <version>0.0.0</version>
  <description>TODO: Package description</description>
  <maintainer email="walter@todo.todo">walter</maintainer>
  <license>Apache-2.0</license>

  <buildtool_depend>ament_cmake</buildtool_depend>

  <depend>rclcpp</depend>
  <depend>std_msgs</depend>

  <test_depend>ament_lint_auto</test_depend>
  <test_depend>ament_lint_common</test_depend>

  <export>
    <build_type>ament_cmake</build_type>
  </export>
</package>
```

`package.xml` follows the format defined in [REP 149](https://ros.org/reps/rep-0149.html){:target="_blank"}. Before you publish a package, replace the `TODO` description and check the maintainer email. The most important part is the list of **dependencies**, because both colcon and rosdep read it:

| Tag                  | Meaning                                                                                                          |
| -------------------- | ---------------------------------------------------------------------------------------------------------------- |
| `<buildtool_depend>` | A tool needed to build the package, for example `ament_cmake`                                                    |
| `<build_depend>`     | Needed only at build time, for example a header-only library                                                     |
| `<exec_depend>`      | Needed only at run time, for example a package whose launch file you include, or a Python module you import      |
| `<depend>`           | Shortcut for build + build export + exec dependency. The right choice for most C++ dependencies such as `rclcpp` |
| `<test_depend>`      | Needed only to run the tests                                                                                     |

Keep `package.xml` complete and accurate. colcon uses it to decide the build order of the packages in a workspace, and `rosdep` uses it to install what is missing. A dependency that is used in the code but not declared in `package.xml` may build fine on your machine, where it happens to be installed, and fail everywhere else.

## Installing dependencies with rosdep

When you clone a package written by someone else, the first question is: "what do I need to install to build it?". You don't have to read the `package.xml` files and run `apt` by hand: **rosdep** does it for you. It reads the dependencies of every package in `src`, maps each name to the right system package for your distribution (for example `rclcpp` becomes `ros-jazzy-rclcpp`), and installs what is missing.

We initialized rosdep in the installation tutorial. From the root of the workspace:

```bash
cd ~/ros2_ws
rosdep install --from-paths src --ignore-src -y -r
```

- `--from-paths src` scans every package in `src`.
- `--ignore-src` skips the dependencies that are themselves packages in `src`, because colcon will build them.
- `-y` answers "yes" to the `apt` prompts.
- `-r` continues even if a dependency cannot be resolved, so you can see all the problems at once.

When everything is installed, the output is short:

```bash
#All required rosdeps installed successfully
```

> :bulb: **TIP**: run `rosdep update` from time to time, and always before installing the dependencies of a workspace you just cloned, to refresh the rosdep database.

## Building with colcon

**colcon** (*collective construction*) is the build tool of ROS 2. It does not compile anything itself: it finds the packages in the workspace, sorts them according to the dependencies declared in their `package.xml`, and calls the right build system for each one (CMake for `ament_cmake`, setuptools for `ament_python`), building independent packages in parallel.

Always run colcon from the **root** of the workspace, never from `src`:

```bash
cd ~/ros2_ws
colcon build --symlink-install
```

```bash
Starting >>> my_cpp_pkg
Starting >>> my_py_pkg
Finished <<< my_cpp_pkg [1.73s]
Finished <<< my_py_pkg [2.23s]

Summary: 2 packages finished [2.38s]
```

Always read the `Summary` line. When a package fails, it reads `1 package failed: my_cpp_pkg`, and the packages that depend on it are not built at all. A package that has never been built successfully is not in `install`, and you will get "Package not found" if you try to run it. If an older build had succeeded, things are even more confusing: you keep running the old version without noticing.

> :pushpin: **Note**: if you run `colcon build` from `~/ros2_ws/src` by mistake, colcon creates a second set of `build`, `install` and `log` folders *inside* `src`, which is effectively a different workspace. Your `~/.bashrc` keeps sourcing `~/ros2_ws/install`, which does not contain the new build. Delete `src/build`, `src/install` and `src/log`, and build again from the root.

### `--symlink-install`

By default colcon **copies** files into `install`. With `--symlink-install`, it creates **symbolic links** to the files in `src` wherever possible: Python modules, launch files, YAML configuration files, URDF files. The practical effect is that you can edit a Python node, a launch file or a parameter file, and the change is live immediately, without rebuilding.

It does not help with C++: compiled code must always be rebuilt. And for Python packages, if you add a **new** entry point in `setup.py` or a new file in `data_files`, you still need to run `colcon build` once to create it.

I use `--symlink-install` in every development workspace. The only time I don't is when I prepare an installation that must be independent from the source folder, for example to copy it to another machine.

### The colcon options you will use every day

| Command                                                | What it does                                                                                                                                       |
| ------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| `colcon build --packages-select my_cpp_pkg`            | Builds only the listed packages. Fast, but you must make sure their dependencies are already built                                                 |
| `colcon build --packages-up-to my_cpp_pkg`             | Builds the package **and all its dependencies** in the workspace                                                                                   |
| `colcon build --packages-skip my_py_pkg`               | Builds everything except the listed packages                                                                                                       |
| `colcon build --cmake-args -DCMAKE_BUILD_TYPE=Release` | Passes options to CMake. `Release` enables compiler optimizations: without a build type, C++ code is compiled without them and can run much slower |
| `colcon build --parallel-workers 2`                    | Limits the number of packages built in parallel. Essential on boards with little RAM, like the Raspberry Pi or the Jetson Orin Nano                |
| `colcon build --event-handlers console_direct+`        | Prints the full output of the compiler in the terminal, instead of only the summary                                                                |
| `colcon build --continue-on-error`                     | Keeps building the packages that do not depend on a failed one                                                                                     |
| `colcon list`                                          | Lists the packages found in the workspace and their build type                                                                                     |
| `colcon graph`                                         | Shows the dependency graph between the packages of the workspace                                                                                   |
| `colcon test` / `colcon test-result --verbose`         | Runs the tests of the packages and shows the results                                                                                               |

> :bulb: **TIP**: build in one terminal and run your nodes in another. The official ROS 2 documentation recommends not to source an overlay in the same terminal where you build it, because building in an environment where that same overlay is already sourced can produce confusing results. My routine is one terminal dedicated to `colcon build`, and the others for running and testing.

### A real example: building a project from source

Everything we have seen so far comes together when you build a real project from source. As an example, this is the sequence of commands I usually type to build the [ZED ROS 2 wrapper](https://github.com/stereolabs/zed-ros2-wrapper){:target="_blank"}, an open source project of which I am one of the main maintainers:

```bash
cd ~/ros2_ws/src/
git clone https://github.com/stereolabs/zed-ros2-wrapper.git
cd ..
sudo apt update
rosdep update
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install --cmake-args=-DCMAKE_BUILD_TYPE=Release --parallel-workers $(nproc)
source install/local_setup.bash
```

You can now read every line: clone the sources into `src`, let rosdep install the dependencies declared in the `package.xml` files, build an optimized version with colcon, and source the overlay. The repository contains several packages that depend on each other, and colcon builds them in the correct order without any help. This project also needs its camera SDK installed before building, a dependency that rosdep cannot install for you.

Sourcing the overlay right after the build, in the same terminal, looks like it contradicts the previous tip. It is fine at the end of a one-off build like this one, when you won't run `colcon build` again in that terminal. During development, when you rebuild many times, keep building and running in separate terminals.

## Running your nodes

Open a **new terminal**, source the workspace, and run the two "hello world" nodes:

```bash
source ~/ros2_ws/install/setup.bash
ros2 run my_cpp_pkg hello_node
ros2 run my_py_pkg hello_node
```

```bash
hello world my_cpp_pkg package
Hi from my_py_pkg.
```

They are not real ROS 2 nodes yet: they print a line and exit, without creating a node or communicating with anything. Writing real nodes is the subject of the next tutorial of this series, [ROS 2 Publisher and Subscriber in C++ and Python](/tutorials/ros2/ros2-publisher-subscriber/). What matters now is that the packages are built, installed, and found by ROS 2.

> :bulb: **TIP**: `ros2 pkg executables <package_name>` lists the executables that `ros2 run` can find in a package. If your node is not in the list, the problem is in the `install()` rule or in the `entry_points`, not in your code.
>
> ```bash
> $ ros2 pkg executables my_py_pkg
> my_py_pkg hello_node
> ```

## Troubleshooting "Package not found"

We can finally explain the error from the introduction. `ros2 run` searches the package in the prefixes listed in `AMENT_PREFIX_PATH`; "Package not found" means that no sourced workspace contains it. Go through these checks in order:

1. **The workspace is not sourced in this terminal.** Every new terminal starts from scratch. Run `source ~/ros2_ws/install/setup.bash`, or make it permanent with the `~/.bashrc` configuration of the installation tutorial.
2. **The package was created after you sourced the workspace.** `local_setup.bash` registers the packages that exist when you source it. If you create and build a new package in a terminal where the workspace was already sourced, that terminal does not see it until you source the workspace again:

   ```bash
   $ colcon build --packages-select late_pkg
   Summary: 1 package finished [2.03s]
   $ ros2 run late_pkg hello_node
   Package 'late_pkg' not found
   $ source install/local_setup.bash
   $ ros2 run late_pkg hello_node
   Hi from late_pkg.
   ```

3. **The build failed.** Read the `Summary` line of `colcon build`. A package that never built successfully is not installed. If an older build had succeeded, the package is found, but you are running that old version.
4. **You built in the wrong place.** Check that `~/ros2_ws/install/<package_name>` exists. If it doesn't, look for `build`/`install` folders inside `src`, or in another workspace.
5. **The name is wrong.** The package name is the `<name>` in `package.xml`, which may differ from the folder name. `colcon list` shows the real names.

Use `ros2 pkg prefix <package_name>` to check the result: it prints the install prefix if the package is found, and "Package not found" if it isn't.

### "No executable found"

This is the sibling error: the package **is** found, but the executable is not in its `lib/<package_name>` folder. The usual causes:

- **C++**: the `install(TARGETS <executable> DESTINATION lib/${PROJECT_NAME})` rule is missing in `CMakeLists.txt`. The executable is compiled into `build`, but never copied into `install`.
- **Python**: the executable is not declared in the `entry_points` of `setup.py`, or you added it there but did not rebuild. Entry points are created by `colcon build`, even with `--symlink-install`.
- **A typo** in the executable name. Use `ros2 pkg executables <package_name>`, or press `TAB` twice after the package name, to see the real names.

## Conclusion

In this tutorial we opened the "black box" that we used in the previous tutorials. A **workspace** is a folder with a `src` directory that you own and three folders that colcon generates. Workspaces stack on top of each other as **underlay** and **overlay**: you source them from the bottom up, and ROS 2 resolves packages from the top down, so your packages can shadow the ones installed with `apt`. A **package** is defined by its `package.xml`, whose dependencies drive both `rosdep` and the build order of **colcon**. Finally, the dreaded "Package not found" is almost always a sourcing problem, and `ros2 pkg prefix` tells you in a second whether ROS 2 can see your package.

With the packages in place, the next step is to understand how the nodes they contain talk to each other.

## Test your knowledge

**1. Which folders of a ROS 2 workspace are generated by colcon and can be safely deleted? (select all that apply)**

- a) `src`
- b) `build`
- c) `install`
- d) `log`

<details>
<summary>Show correct answers</summary>
<br>
<strong>b) build, c) install, d) log</strong><br>
<code>build</code>, <code>install</code> and <code>log</code> are generated by <code>colcon build</code> and are recreated from <code>src</code> at the next build. <code>src</code> contains your source code: it is the only folder you edit and the only one to keep under version control.
</details>

---

**2. A package named `turtlesim` exists both in `/opt/ros/jazzy` and in your workspace `~/ros2_ws`. You source `/opt/ros/jazzy/setup.bash` and then `~/ros2_ws/install/local_setup.bash`. Which `turtlesim` does `ros2 run turtlesim turtlesim_node` start?**

- a) The one in `/opt/ros/jazzy`, because the distribution always has priority
- b) The one in `~/ros2_ws`, because the overlay shadows the underlay
- c) Neither: ROS 2 reports a conflict and refuses to start
- d) A random one, depending on the order of discovery

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) The one in ~/ros2_ws, because the overlay shadows the underlay</strong><br>
Workspaces are sourced from the bottom up and packages are looked up from the top down: the overlay prefix comes first in <code>AMENT_PREFIX_PATH</code>, so the first match is your copy. <code>ros2 pkg prefix turtlesim</code> confirms which one is used.
</details>

---

**3. In a terminal where nothing has been sourced yet, you run only `source ~/ros2_ws/install/local_setup.bash`. What happens when you run `ros2 run my_py_pkg hello_node`?**

- a) The node starts normally
- b) `Package 'my_py_pkg' not found`
- c) `bash: ros2: command not found`, because the underlay was never sourced
- d) colcon rebuilds the package automatically

<details>
<summary>Show correct answer</summary>
<br>
<strong>c) bash: ros2: command not found, because the underlay was never sourced</strong><br>
<code>local_setup.bash</code> adds only its own workspace to the environment and assumes the underlays are already sourced. The <code>ros2</code> command itself lives in the <code>/opt/ros/jazzy</code> underlay. Use <code>setup.bash</code>, which sources the underlays recorded at build time, or source <code>/opt/ros/jazzy/setup.bash</code> first.
</details>

---

**4. You added a new Python node to an `ament_python` package and built the workspace with `--symlink-install`, but `ros2 run` says "No executable found". What is the most likely cause?**

- a) Python packages cannot be built with `--symlink-install`
- b) The node is not declared in the `entry_points` section of `setup.py`
- c) The node is not listed in `CMakeLists.txt`
- d) The ROS 2 daemon must be restarted

<details>
<summary>Show correct answer</summary>
<br>
<strong>b) The node is not declared in the entry_points section of setup.py</strong><br>
For Python packages, each executable is created from a <code>console_scripts</code> entry point in <code>setup.py</code>. An <code>ament_python</code> package has no <code>CMakeLists.txt</code>. Even with <code>--symlink-install</code>, a new entry point requires running <code>colcon build</code> once.
</details>

---

**5. Which `package.xml` tag declares a dependency needed at build time and at run time, and is the right choice for `rclcpp` in a C++ package?**

- a) `<build_depend>`
- b) `<exec_depend>`
- c) `<depend>`
- d) `<buildtool_depend>`

<details>
<summary>Show correct answer</summary>
<br>
<strong>c) &lt;depend&gt;</strong><br>
<code>&lt;depend&gt;</code> is a shortcut for build, build export and exec dependency. <code>&lt;build_depend&gt;</code> and <code>&lt;exec_depend&gt;</code> cover only one phase, and <code>&lt;buildtool_depend&gt;</code> is reserved for build tools such as <code>ament_cmake</code>.
</details>

---

**6. Which statements about colcon and rosdep are correct? (select all that apply)**

- a) `rosdep install --from-paths src --ignore-src -y` installs the system dependencies declared in the `package.xml` files of the workspace
- b) `colcon build --packages-up-to my_pkg` builds `my_pkg` and all its dependencies in the workspace
- c) colcon decides the build order from the dependencies declared in `package.xml`
- d) colcon should be run from the `src` folder of the workspace
- e) Passing `--cmake-args -DCMAKE_BUILD_TYPE=Release` enables compiler optimizations for C++ packages

<details>
<summary>Show correct answers</summary>
<br>
<strong>a, b, c, e</strong><br>
colcon must be run from the <strong>root</strong> of the workspace (d is wrong): running it from <code>src</code> creates a second set of <code>build</code>, <code>install</code> and <code>log</code> folders inside <code>src</code>, which your shell configuration does not source. All the other statements are correct.
</details>

---

## What's next

The next tutorial of this series turns the two packages into real nodes that talk to each other: [ROS 2 Publisher and Subscriber in C++ and Python](/tutorials/ros2/ros2-publisher-subscriber/).

**Happy robotics programming!** :robot:
