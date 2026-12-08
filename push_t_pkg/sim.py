import math

from geometry_msgs.msg import Point
import numpy as np
from push_t_pkg.helpers import add_pusher, add_t, add_walls, create_space
import pymunk
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Float32


class Sim(Node):

    def __init__(self):
        super().__init__('sim')

        self.p_pos_pub = self.create_publisher(Point, 'pusher_pos', 10)
        self.t_pos_pub = self.create_publisher(Point, 't_pos', 10)
        self.t_angle_pub = self.create_publisher(Float32, 't_angle', 10)

        self.target_sub = self.create_subscription(Point, 'target', self.target_callback, 10)

        self.space = create_space()
        self.t = add_t(self.space, position=tuple(np.random.uniform(100, 400, size=2)),
                       angle=np.random.uniform(0, 2 * math.pi))
        self.pusher = add_pusher(self.space, position=tuple(np.random.uniform(50, 450, size=2)))
        add_walls(self.space)

        self.pusher_target = self.pusher.position   # hold still until a target arrives

        self.dt = self.declare_parameter('dt', 1 / 60).value
        self.timer = self.create_timer(self.dt, self.timer_callback)

    def target_callback(self, msg):
        self.pusher_target = pymunk.Vec2d(msg.x, msg.y)

    def timer_callback(self):
        k_p, k_v = 100, 20      # PD controller
        accel = k_p * (self.pusher_target - self.pusher.position) - k_v * self.pusher.velocity
        self.pusher.velocity += accel * self.dt

        self.space.step(self.dt)

        p_msg = Point(x=self.pusher.position.x, y=self.pusher.position.y)
        t_msg = Point(x=self.t.position.x, y=self.t.position.y)
        a_msg = Float32(data=self.t.angle)
        self.p_pos_pub.publish(p_msg)
        self.t_pos_pub.publish(t_msg)
        self.t_angle_pub.publish(a_msg)


def main() -> None:
    rclpy.init()

    sim = Sim()

    try:
        rclpy.spin(sim)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass

    sim.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
