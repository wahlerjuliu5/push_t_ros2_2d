from geometry_msgs.msg import Pose
from push_t_pkg.helpers import coverage, GOAL_ANGLE, GOAL_POS, quaternion_to_angle
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Bool, Float32
from std_srvs.srv import Trigger


SOLVED_THRESHOLD = 0.95


class Task(Node):

    def __init__(self):
        super().__init__('task')

        self.c_pub = self.create_publisher(Float32, 'coverage', 10)
        self.solved_pub = self.create_publisher(Bool, 'solved', 10)

        self.t_pose_sub = self.create_subscription(Pose, 't_pose', self.t_pose_callback, 10)

        self.reset_client = self.create_client(Trigger, 'reset')
        self.reset_requested = False

    def t_pose_callback(self, msg):
        angle = quaternion_to_angle(msg.orientation.z, msg.orientation.w)
        c = coverage((msg.position.x, msg.position.y), angle, GOAL_POS, GOAL_ANGLE)
        solved = c >= SOLVED_THRESHOLD

        self.c_pub.publish(Float32(data=c))
        self.solved_pub.publish(Bool(data=solved))

        if not solved:
            self.reset_requested = False   # the sim has moved on, a new solve may reset again
        elif not self.reset_requested:
            if self.reset_client.service_is_ready():
                self.get_logger().info(f'Solved ({c:.0%}), resetting')
                self.reset_client.call_async(Trigger.Request())   # never block in a callback
                self.reset_requested = True
            else:
                self.get_logger().warn('Solved, but no reset service', throttle_duration_sec=2)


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
