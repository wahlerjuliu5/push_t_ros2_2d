import math

import pymunk
from shapely.geometry import Polygon
from shapely.ops import unary_union


GOAL_POS = (256, 256)
GOAL_ANGLE = math.pi / 4

T_PARTS = [
    [(-60, 0), (60, 0), (60, 30), (-60, 30)],      # bar
    [(-15, 30), (15, 30), (15, 120), (-15, 120)],  # stem
]


def create_space():
    space = pymunk.Space()
    space.gravity = (0, 0)
    space.damping = 0.1
    return space


def add_t(space, position, angle):
    body = pymunk.Body()

    bar = pymunk.Poly(body, T_PARTS[0])
    stem = pymunk.Poly(body, T_PARTS[1])

    for shape in (bar, stem):
        shape.density = 0.001
        shape.friction = 1.0

    body.position = position
    body.angle = angle
    space.add(body, bar, stem)
    return body


def add_pusher(space, position):
    body = pymunk.Body(body_type=pymunk.Body.KINEMATIC)

    shape = pymunk.Circle(body, radius=15)
    shape.friction = 1.0

    body.position = position
    space.add(body, shape)
    return body


def add_walls(space, size=512, thickness=5):
    corners = [(0, 0), (size, 0), (size, size), (0, size)]
    walls = []
    for a, b in zip(corners, corners[1:] + corners[:1]):   # pairs: top, right, bottom, left
        wall = pymunk.Segment(space.static_body, a, b, thickness)
        wall.friction = 1.0
        walls.append(wall)
    space.add(*walls)


def t_polygons(position, angle):
    pos = pymunk.Vec2d(*position)
    return [[pos + pymunk.Vec2d(*v).rotated(angle) for v in part] for part in T_PARTS]


def t_shape(position, angle):
    parts = [Polygon([(p.x, p.y) for p in poly]) for poly in t_polygons(position, angle)]
    return unary_union(parts)


def coverage(t_pos, t_angle, goal_pos, goal_angle):
    t = t_shape(t_pos, t_angle)
    goal = t_shape(goal_pos, goal_angle)
    overlap = t.intersection(goal).area
    return overlap / goal.area


def angle_to_quaternion(angle):   # rotation about z only: returns (z, w)
    return math.sin(angle / 2), math.cos(angle / 2)


def quaternion_to_angle(z, w):
    return 2 * math.atan2(z, w)
