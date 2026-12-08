from geometry_msgs.msg import Point
from push_t_pkg.helpers import GOAL_ANGLE, GOAL_POS, t_polygons
import pygame
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Float32


class Client(Node):

    def __init__(self):
        super().__init__('client')
        self.target_pub = self.create_publisher(Point, 'target', 10)

        self.p_pos_sub = self.create_subscription(
            Point, 'pusher_pos', self.pusher_pos_callback, 10)
        self.t_pos_sub = self.create_subscription(Point, 't_pos', self.t_pos_callback, 10)
        self.t_angle_sub = self.create_subscription(Float32, 't_angle', self.t_angle_callback, 10)
        self.c_sub = self.create_subscription(Float32, 'coverage', self.coverage_callback, 10)

        self.pusher_target = None   # set on first mouse motion
        self.pusher_pos = None
        self.t_pos = None
        self.t_angle = None
        self.coverage = 0.0

        dt = 1 / 60
        self.timer = self.create_timer(dt, self.timer_callback)

        pygame.init()
        self.screen = pygame.display.set_mode((512, 512))

    def pusher_pos_callback(self, msg):
        self.pusher_pos = (msg.x, msg.y)

    def t_pos_callback(self, msg):
        self.t_pos = (msg.x, msg.y)

    def t_angle_callback(self, msg):
        self.t_angle = msg.data

    def coverage_callback(self, msg):
        self.coverage = msg.data

    def timer_callback(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                raise SystemExit
            if event.type == pygame.MOUSEMOTION:   # get_pos() returns (0, 0) in the VM
                margin = 5 + 15   # wall thickness + pusher size
                self.pusher_target = (
                    min(max(event.pos[0], margin), 512 - margin),
                    min(max(event.pos[1], margin), 512 - margin),
                )

        self.screen.fill((255, 255, 255))

        # Goal
        for poly in t_polygons(GOAL_POS, GOAL_ANGLE):
            pygame.draw.polygon(self.screen, (136, 149, 141), [(p.x, p.y) for p in poly])

        # T
        if self.t_pos is not None and self.t_angle is not None:
            for poly in t_polygons(self.t_pos, self.t_angle):
                pygame.draw.polygon(self.screen, (47, 75, 38), [(p.x, p.y) for p in poly])

        # Pusher
        if self.pusher_pos is not None:
            pygame.draw.circle(self.screen, (5, 5, 23), self.pusher_pos, 15)

        pygame.display.set_caption(f'Push-T   coverage {self.coverage:.0%}')
        pygame.display.flip()

        if self.pusher_target is not None:
            msg = Point(x=float(self.pusher_target[0]), y=float(self.pusher_target[1]))
            self.target_pub.publish(msg)


def main():
    rclpy.init()

    client = Client()

    try:
        rclpy.spin(client)
    except (KeyboardInterrupt, ExternalShutdownException, SystemExit):
        pass

    pygame.quit()
    client.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
