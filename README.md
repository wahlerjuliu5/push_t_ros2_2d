# push_t_ros2_2d

The Push-T task in ROS 2: push a T-shaped block onto a goal pose with a round pusher.
The ROS package inside is called `push_t_pkg`.
Physics run in pymunk, the window in pygame, and scoring with shapely.
## Demo

![Push-T demo](media/push_t_demo.gif)

## Nodes

```mermaid
flowchart LR
    client("<b> client </b><br><small> pygame window</small>")
    sim("<b> sim </b><br><small> pymunk physics</small>")
    task("<b> task </b><br><small> coverage scoring</small>")

    client -- "/target<i> Point </i>" --> sim
    sim -- "/pusher_pos<i> Point </i><br>/t_pose<i> Pose </i>" --> client
    sim -- "/t_pose<i> Pose </i>" --> task
    task -- "/coverage<i> Float32 </i>" --> client

    classDef ros fill:#E26D5A,stroke:#F5B700,stroke-width:2px,color:#fff
    class client,sim,task ros
    linkStyle default stroke:#8EA4D2,stroke-width:2px
```

- **sim**: headless physics at 60 Hz. A PD controller drives the pusher toward `/target`,
  clamped to the play area. The `/reset` service starts a new random episode.
  Parameter: `dt` (default `1/60`).
- **client**: pygame window. Publishes the mouse position as the target and draws the
  goal, the T and the pusher.
- **task**: scores every new T pose: how much of the goal the T covers (0 to 1).
  Also publishes `/solved` (`Bool`); at 95% it calls the sim's `/reset` service.

Reset by hand with `ros2 service call /reset std_srvs/srv/Trigger`.

## Requirements

ROS 2 with `rclpy`, `geometry_msgs`, `std_msgs` and `std_srvs`, plus these Python packages:

```bash
pip install --user --break-system-packages pymunk pygame shapely
```

## Build and run

Clone this repo into `~/ros2_ws/src`, then:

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

Move the mouse in the window to push the red T onto the blue goal.
