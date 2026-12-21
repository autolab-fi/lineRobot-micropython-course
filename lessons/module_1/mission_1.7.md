---
index: 7
module: module_1
task: sequential_navigation
previous: maneuvering
next: electric_motors
---

# Mission 1.7 Sequential navigation

**Completion:** Pass **Check in simulator** or **Verify on robot**.

## Objective

Create a complex route visiting multiple waypoints and learn how to document your code using comments.

![Intermediate](https://img.shields.io/badge/Difficulty-Intermediate-orange)

## Introduction

You have mastered the controls: moving, turning, and using variables. Now, you are ready for your first real navigation.

A real mission is never just "drive forward." It involves a sequence of actions: "Go to the crater, turn left, approach the solar panel, turn right..." As your programs get longer, they can become hard to read. In this mission, we will learn how to organize long code and navigate a complex route.

## Theory

### 1. Sequential Execution
Throughout the preceding lessons, you've been creating programs. Let's define what a program is: a program is an ordered sequence of commands. These commands are executed by a designated executor, which, in our case, is the robot.
The robot reads your code from **top to bottom**, line by line. It will not start the next command until the previous one is finished.

This means the **order** of your commands is critical. If you swap a "Turn" and a "Move," the robot will end up in a completely different place!

### 2. Comments (The "Mission Logs")
When writing long programs, it is easy to forget what a specific block of code does. To help yourself (and other engineers), you can use **Comments**.

A comment is a line of text that the computer **ignores**. It is meant only for humans. In Python, we create a comment using the hash symbol (`#`).

```python
# This is a comment. The robot ignores it.
robot.move_forward_distance(20) # You can also write comments here
```

**Why use comments?**
* **Organization:** Separate your code into logical blocks (e.g., `# Section 1: Leaving Base`).
* **Debugging:** Quickly disable a line of code without deleting it.

## Assignment

Collect geological samples at four mineral markers on the lunar track.

Start facing right. Visit all four checkpoints in order. Write **at least three Python comments** to explain the stages of your route, for example `# Turn towards checkpoint 2`.

| Segment | Move forward | Then turn |
|---|---:|---|
| Start → 1 | 20 cm | Left 90° |
| 1 → 2 | 15 cm | Right 90° |
| 2 → 3 | 20 cm | Right 90° |
| 3 → 4 | 15 cm | Finish |

```text
                  2 ── 20 cm ──> 3
                  ↑             │
                15 cm         15 cm
                  │             ↓
Start ── 20 cm ──> 1             4
```

## Physical verification

On either rover, pass closer than 6 cm to each target in order. At the fourth target, stay within 6 cm and hold still for at least 0.75 seconds. The camera checks the route, so two consecutive 45° turns can replace a 90° turn.

## Check your work

Practise one segment at a time. At checkpoint 4 the rover should be level with its starting point and facing down. Submit the full route for grading.

Open **Motors, Loops & Functions** in Moodle to continue.
