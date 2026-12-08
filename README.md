# push_t_pkg

The Push-T task in ROS 2: push a T-shaped block onto a goal pose with a round pusher.
Physics run in pymunk, the window in pygame, and scoring with shapely.

## Nodes

```mermaid
flowchart LR
    client([client])
    sim([sim])
    task([task])

    target["/target<br>Point"]
    pusher_pos["/pusher_pos<br>Point"]
    t_pos["/t_pos<br>Point"]
    t_angle["/t_angle<br>Float32"]
    coverage["/coverage<br>Float32"]

    client --> target --> sim
    sim --> pusher_pos & t_pos & t_angle
    pusher_pos & t_pos & t_angle --> client
    t_pos & t_angle --> task
    task --> coverage --> client
```

Rounded shapes are nodes, boxes are topics (with their message type).

- **sim**: headless physics at 60 Hz. A PD controller drives the pusher toward `/target`.
  Parameter: `dt` (default `1/60`).
- **client**: pygame window. Publishes the mouse position as the target and draws the
  goal, the T and the pusher.
- **task**: computes how much of the goal the T covers (0 to 1).

## Requirements

ROS 2 with `rclpy`, `geometry_msgs` and `std_msgs`, plus these Python packages:

```bash
pip install --user --break-system-packages pymunk pygame shapely
```

## Build and run

```bash
cd ~/ros2_ws
colcon build --symlink-install --packages-select push_t_pkg
source install/setup.bash
```

Run each node in its own terminal (source the workspace in each):

```bash
ros2 run push_t_pkg sim
ros2 run push_t_pkg task
ros2 run push_t_pkg client
```

Move the mouse in the window to push the T onto the grey goal.
