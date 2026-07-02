import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray


class CartPoleController(Node):

    def __init__(self):
        super().__init__('cart_pole_controller')
        self.cart_pos = 0.0
        self.cart_vel = 0.0
        self.pole_1_pos = 0.0
        self.pole_1_vel = 0.0
        self.pole_2_pos = 0.0
        self.pole_2_vel = 0.0
        self.joint_state_sub = self.create_subscription(
            JointState, '/joint_states', self.joint_state_callback, 10)
        self.effort_pub = self.create_publisher(
            Float64MultiArray, '/cart_effort_controller/commands', 10)
        self.timer = self.create_timer(0.01, self.control_loop)

    def joint_state_callback(self, msg):
        for name, pos, vel in zip(msg.name, msg.position, msg.velocity):
            if name == 'slider_joint':
                self.cart_pos = pos
                self.cart_vel = vel
            elif name == 'pole_joint':
                self.pole_1_pos = pos
                self.pole_1_vel = vel
            elif name == 'pole_pole_joint':
                self.pole_2_pos = pos
                self.pole_2_vel = vel

    def control_loop(self):
        effort = 0.0  # control law goes here
        msg = Float64MultiArray()
        msg.data = [effort]
        self.effort_pub.publish(msg)


def main():
    rclpy.init()
    node = CartPoleController()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
