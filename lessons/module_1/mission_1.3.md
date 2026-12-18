---
index: 3
module: module_1
task: license_to_drive
previous: test_drive
next: directional_movement
---

# Mission 1.3 License to drive

**Completion:** Pass **Verify on robot**. The simulator is available for practice.

## Objective

Understand the structure of a Python robotics program and write your own code to control the robot.

![Beginner](https://img.shields.io/badge/Difficulty-Beginner-green)

## Introduction

In this lesson, we are granting you the driver's license. Today, you will be writing the program on your own without the instructor's help. However, first, let's cover some important programming concepts that will help you control the robot effectively.

## Theory

To write a complete program, we need a specific "recipe" with three ingredients. We already know one (Creation), now let's learn the others: **Import** and **Command**.

### 1. Import (Getting the tools)
Before we can build anything, we need tools. In Python, code is organized into **libraries**.
The line:
```python
from lineRobot import Robot
```
tells Python to open the `lineRobot` library and take out the `Robot` tool. Without this, the computer won't know what a "Robot" is.

### 2. Command (Action and Parameter)
Once we have our robot object, we can give it orders using **functions**. A function is a specific instruction.
```python
robot.move_forward_seconds(3)
```
Notice the structure:
* **`robot.`**: We specify *who* performs the action.
* **`move_forward_seconds`**: The command (Function).
* **`(3)`**: The **Parameter**.

In this example, `3` tells the method how long to drive forward, in seconds.

## Assignment

It is time to drive on your own!
Write a complete program that drives the robot forward for **5 seconds**. The earlier three-second example shows how the command works. Practise in the simulator, then select **Verify on robot** for credit.

## Conclusion

Congratulations! You have successfully analyzed the anatomy of a robotics program. You now understand how to import tools, create a robot object, and use parameters to control its behavior. Keep your license safe; you'll need it for the complex maneuvers ahead!
