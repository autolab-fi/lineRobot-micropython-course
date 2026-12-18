---
index: 2
module: module_1
task: test_drive
previous: welcome
next: license_to_drive
---

# Mission 1.2 Test drive

**Completion:** Pass **Check in simulator** or **Verify on robot**.

## Objective

Create a Python object that controls the rover and make it drive forward for **3 seconds**.

![Beginner](https://img.shields.io/badge/Difficulty-Beginner-green)

![Picture of the robot](https://github.com/autolab-fi/lineRobot-micropython-course/blob/main/images/module-1/robot.jpg?raw=true)


## How Python controls the rover

The `lineRobot` library provides a class called `Robot`. A class defines what an object can do. Calling `Robot()` creates an object. In the following line, `robot` is the name you give that object.

```python
robot = Robot()
```

Python distinguishes uppercase and lowercase letters. In `robot.move_forward_seconds(3)`, the part before the dot identifies the object. The part after the dot tells it what to do. The number in parentheses sets the duration in seconds.

## Assignment

1. Copy the full program into the editor.

```python
from lineRobot import Robot

robot = Robot()
robot.move_forward_seconds(3)
```

2. Select **Test in simulator** to practise. Watch the rover move forward and stop.
3. Submit the program using one of the graded options above.

## Check your work

This program has no `print()` call, so a quiet Output panel is normal. Check the motion and the verification result. If you see a name error, compare the spelling and capitalization of `Robot` and `robot` with the example.
