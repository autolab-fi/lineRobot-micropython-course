---
index: 4
module: module_1
task: directional_movement
previous: license_to_drive
next: python_variables_commands
---

# Mission 1.4 Directional Movement

**Completion:** Pass **Check in simulator** or **Verify on robot**.

## Objective

Drive **35 cm backward** and then **20 cm forward**. Keep the rover facing its original direction.

![Beginner](https://img.shields.io/badge/Difficulty-Beginner-green)

## From time to distance

In the previous lesson you set the duration in seconds. Here you specify a distance in centimetres. The method name determines the direction, so the distance is positive in both calls.

| Command | Action |
|---|---|
| `robot.move_backward_distance(d)` | Reverse by `d` centimetres |
| `robot.move_forward_distance(d)` | Drive forward by `d` centimetres |

![Rover movement directions](https://api.ondroid.org/media/courses/9/images/module-1/robot_directions.png)

## Assignment

Import the `Robot` class and create a robot object. Use the two distance commands above, replacing `d` with the distance for each leg. Start with the backward movement.

## Check your work

The rover travels 55 cm in total and finishes about 15 cm behind its starting position. A single 15 cm movement skips the two required legs.
