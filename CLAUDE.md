# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

A double inverted pendulum (cart-pole) physics simulation built as a ROS2 Jazzy package, simulated in Gazebo Harmonic via `ros_gz_sim`. The robot model (`src/cart_pole/urdf/cart_pole.urdf.xacro`) is a cart on a prismatic slider joint with two pendulum links (`pole_1`, `pole_2`) connected by continuous joints — a double pendulum, not a single inverted pendulum.

The project is currently physics/model only: there is no controller yet. See "Planned work" below for the intended next steps, taken from README.md.

## Environment: everything runs inside Docker

There is no ROS2 install on the host. All development happens inside the `ros2_dev` container defined in `docker-compose.yml`, built from `Dockerfile` (`ros:jazzy-ros-base` + Gazebo Harmonic + `ros2_control`/`ros2-controllers` + `gz_ros2_control`).

```
docker compose up -d       # build + start the container (first time / after Dockerfile changes)
docker start ros2_dev      # start existing container
docker exec -it ros2_dev bash   # enter the container
docker stop ros2_dev       # stop
```

`./src` is bind-mounted to `/ros2_ws/src` in the container, so edits from the host are immediately visible inside. All `colcon`/`ros2` commands below are run **inside the container**, from `/ros2_ws`.

## Common commands (inside the container, from `/ros2_ws`)

```
colcon build                                   # build the workspace
source install/setup.bash                      # source after every build, in each new shell
ros2 launch cart_pole simulation.launch.py     # launch Gazebo + spawn the robot
```

The package (`src/cart_pole`) is a pure `ament_python` package (no C++/CMake). There are no automated tests configured yet.

Build/install/log artifacts (`src/build/`, `src/install/`, `src/log/`) are checked into this repo (not gitignored) — this appears intentional given the current setup, so don't assume they're disposable without checking, but do not hand-edit generated files under these directories.

## Architecture

- `src/cart_pole/urdf/cart_pole.urdf.xacro` — the robot description (xacro). Defines the kinematic chain: `world` → `slider_joint` (prismatic, cart) → `pole_joint` (continuous, pole_1) → `pole_pole_joint` (continuous, pole_2). Physical properties (masses, lengths, friction) are xacro properties at the top of the file.
- `src/cart_pole/launch/simulation.launch.py` — the only launch file. It renders the xacro via the `xacro` executable (using `Command`/`ParameterValue`, not a static file), starts `ros_gz_sim`'s `gz_sim.launch.py` with an empty world, runs `robot_state_publisher` with the rendered description, and spawns the robot into Gazebo via `ros_gz_sim`'s `create` executable.
- `src/cart_pole/cart_pole/` — the Python package for nodes; currently empty (`__init__.py` only). Any future controller node goes here and must be registered in `setup.py`'s `entry_points['console_scripts']`.
- `src/cart_pole/config/` — empty; intended location for future controller YAML (controller_manager config).
- `src/cart_pole/setup.py` — package manifest for `ament_python`; installs `launch/` and `urdf/` as share data. New data directories (e.g. `config/`) need to be added to `data_files` here to be installed.
- `src/cart_pole/package.xml` — ROS package dependencies (`robot_state_publisher`, `xacro`, `ros_gz_sim`). New dependencies (e.g. `ros2_control`, `gz_ros2_control`, `controller_manager`, `joint_state_broadcaster`) need to be added here when the control stack is introduced.

## Planned work (from README.md)

The simulation currently has no control loop — the pole(s) will just fall under gravity. The intended path to a working controller, in order:

1. Add `<ros2_control>` to the URDF: declare `slider_joint` as an effort `command_interface`, and all three joints as `position`/`velocity` `state_interfaces`.
2. Add the `gz_ros2_control` Gazebo plugin to the URDF to bridge sim hardware to the `ros2_control` layer.
3. Write a controller YAML in `src/cart_pole/config/` defining controllers for the `controller_manager` (e.g. a `JointGroupEffortController` for the slider, or a custom LQR/PD/MPC controller).
4. Write the controller node (Python or C++) under `src/cart_pole/cart_pole/`: subscribes to `/joint_states`, computes a control law, publishes to the effort command topic.
5. Update `simulation.launch.py` to spawn `controller_manager` and load controllers via spawner nodes.
6. Register the new node in `setup.py`'s `entry_points`.
7. Add the corresponding dependencies to `package.xml`.
