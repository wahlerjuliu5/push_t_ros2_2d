import math

from geometry_msgs.msg import Point, Pose, Quaternion
import numpy as np
from push_t_pkg.helpers import add_pusher, add_t, add_walls, angle_to_quaternion, create_space
import pymunk
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_srvs.srv import Trigger


class Sim(Node):

    def __init__(self):
        super().__init__('sim')

        self.p_pos_pub = self.create_publisher(Point, 'pusher_pos', 10)
        self.t_pose_pub = self.create_publisher(Pose, 't_pose', 10)

        self.target_sub = self.create_subscription(Point, 'target', self.target_callback, 10)
        self.reset_srv = self.create_service(Trigger, 'reset', self.reset_callback)

        self.space = create_space()
        self.t = add_t(self.space, position=(0, 0), angle=0)
        self.pusher = add_pusher(self.space, position=(0, 0))
        add_walls(self.space)
        self.reset()

        self.dt = self.declare_parameter('dt', 1 / 60).value
        self.timer = self.create_timer(self.dt, self.timer_callback)

    def reset(self):
        self.t.position = tuple(np.random.uniform(100, 400, size=2))
        self.t.angle = np.random.uniform(0, 2 * math.pi)
        self.t.velocity = (0, 0)
        self.t.angular_velocity = 0
        self.space.reindex_shapes_for_body(self.t)

        while True:   # spawn the pusher clear of the T
            pos = tuple(np.random.uniform(50, 450, size=2))
            hits = self.space.point_query(pos, 15, pymunk.ShapeFilter())
            if not any(hit.shape.body is self.t for hit in hits):
                break
        self.pusher.position = pos
        self.pusher.velocity = (0, 0)
        self.space.reindex_shapes_for_body(self.pusher)

        self.pusher_target = self.pusher.position   # hold still until a target arrives

    def target_callback(self, msg):
        margin = 5 + 15   # wall thickness + pusher size
        self.pusher_target = pymunk.Vec2d(
            min(max(msg.x, margin), 512 - margin),
            min(max(msg.y, margin), 512 - margin),
        )

    def reset_callback(self, request, response):
        self.reset()
        response.success = True
        response.message = 'new random start'
        return response

    def timer_callback(self):
        k_p, k_v = 100, 20      # PD controller
        accel = k_p * (self.pusher_target - self.pusher.position) - k_v * self.pusher.velocity
        self.pusher.velocity += accel * self.dt

        self.space.step(self.dt)

        p_msg = Point(x=self.pusher.position.x, y=self.pusher.position.y)
        z, w = angle_to_quaternion(self.t.angle)
        t_msg = Pose(position=Point(x=self.t.position.x, y=self.t.position.y),
                     orientation=Quaternion(z=z, w=w))
        self.p_pos_pub.publish(p_msg)
        self.t_pose_pub.publish(t_msg)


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
