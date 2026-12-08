from geometry_msgs.msg import Point
from push_t_pkg.helpers import coverage, GOAL_ANGLE, GOAL_POS
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Float32


class Task(Node):

    def __init__(self):
        super().__init__('task')

        self.c_pub = self.create_publisher(Float32, 'coverage', 10)

        self.t_pos_pub = self.create_subscription(Point, 't_pos', self.t_pos_callback, 10)
        self.t_angle_pub = self.create_subscription(Float32, 't_angle', self.t_angle_callback, 10)

        self.t_pos = None
        self.t_angle = None

        timer_period = 1 / 60
        self.timer = self.create_timer(timer_period, self.timer_callback)

    def t_pos_callback(self, msg):
        self.t_pos = (msg.x, msg.y)

    def t_angle_callback(self, msg):
        self.t_angle = msg.data

    def timer_callback(self):
        if self.t_pos is None or self.t_angle is None:   # no state from the sim yet
            return

        msg = Float32(data=coverage(self.t_pos, self.t_angle, GOAL_POS, GOAL_ANGLE))
        self.c_pub.publish(msg)


def main() -> None:
    rclpy.init()

    task = Task()

    try:
        rclpy.spin(task)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass

    task.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
