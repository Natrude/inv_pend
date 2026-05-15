Double inverted pendulum in ROS2 jazzy

Start: docker start ros2_dev
Enter: docker exec -it ros2_dev bash
Stop: docker stop ros2_dev

To launch simulation:
ros2 launch cart_pole simulation.launch.py

Todo:
Add <ros2_control> to the URDF — declare the slider_joint as a command_interface (effort) and all three joints as state_interfaces (position, velocity). This exposes hardware to control framework.

Add the Gazebo ros2_control plugin to the URDF — gz_ros2_control/GazeboSimROS2ControlPlugin bridges the sim hardware to the ros2_control layer.

Write a controller YAML — defines which controllers to load into the controller_manager (e.g., a JointGroupEffortController for the slider, or a custom one).

Write the controller node — a Python or C++ ROS2 node that subscribes to /joint_states, computes a control law (PD, LQR, MPC, etc.), and publishes to the effort command topic.

Update the launch file — spawn the controller_manager and load your controller(s) via spawner nodes.

Register node in setup.py's entry_points so colcon can install it as an executable.

Add dependencies in package.xml — at minimum ros2_control, gz_ros2_control, controller_manager, and joint_state_broadcaster.