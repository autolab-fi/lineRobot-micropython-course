---
index: 1
module: module_1
task: welcome
previous:
next: test_drive
---

# Mission 1.1 Welcome to Artemis Support Program

**Completion:** Pass **Check in simulator** or **Verify on robot**.

## Objective

Run the supplied diagnostic on the Artemis lunar rover and compare the motion with the commands in the Editor.

![Beginner](https://img.shields.io/badge/Difficulty-Beginner-green)

## Introduction

Welcome, Recruit!

You have been selected for the **Artemis Support Program**. Your goal is to develop and test software for the next generation of lunar rovers. We are returning to the Moon, and this time, we are staying.

To assist the astronauts, we are deploying autonomous **Lunar Terrain Vehicles (LTV)**. Before we send them to the lunar South Pole, they must be tested in our simulation facility.


## The HAMK remote laboratory

Your code controls a real rover in HAMK’s robotics laboratory at **Riihimäki campus**. The lunar setting belongs to this HAMK course; it is separate from the Metropolia Mars laboratory.

![The HAMK lunar rover and its physical track](https://raw.githubusercontent.com/autolab-fi/lineRobot-micropython-course/main/images/course-info/hamk-image.jpg)

## Open the activity from Moodle

Launch each assignment from its own Moodle activity. Ondroid signs you in through LTI. You do not need a separate registration or group key. Allow pop-ups for Moodle if your browser blocks the new tab. If your session expires, open the activity again from Moodle.

## Your workspace

![Example workspace with the lesson, code editor, output and simulator](https://raw.githubusercontent.com/autolab-fi/lineRobot-micropython-course/main/images/module-1/hamk-workspace-20261009.png)

* **Lesson** shows the instructions and completion requirements.
* **Editor** holds your Python program in `main.py`.
* **Output** shows printed messages, errors and verification feedback.
* **Run** shows the simulator or the **Physical lab** view.

Drag the dividers to resize panels. **Reset** in the header restores the layout. Reset in the Editor restores the starter code.

## Assignment

1. Read the starter program and predict where the rover will finish. Select **Test in simulator**. The example drives 15 cm forward and back, turns left and right, then prints `DIAGNOSTIC COMPLETE. SYSTEMS NOMINAL.`
2. Try a change. For example, put `#` before `rover.turn_right()`. Which way does the rover face now? You can change the distances, turns and printed messages. Keep movements short and stay inside the arena.
3. Choose **Check in simulator** or **Verify on robot**. To pass, move at least **3 cm** from the starting point or turn at least **15°** from the starting direction, and finish without errors within **20 seconds**. Returning to the start is fine. No particular route or printed message is required.

The simulator tracks the rover's motion. In the physical lab, the camera needs to see the movement clearly. Check **Output** for the result.

If the diagnostic is missing, save a copy of any edits you want to keep before restoring the starter code with **Reset** in the Editor.

Across the course, 20 core activities accept either target and nine require physical verification. Read the **Completion** line in each lesson.

![HAMK simulator view for practising robot movement](https://raw.githubusercontent.com/autolab-fi/lineRobot-micropython-course/main/images/module-1/hamk-simulator-20261009.png)

## Review a physical verification

![Camera frame from a physical HAMK robot verification on the lunar track](https://raw.githubusercontent.com/autolab-fi/lineRobot-micropython-course/main/images/module-1/hamk-physical-verification-20261009.png)

This frame comes from a successful physical **Simple Line Follower** verification on 9 October 2026. It shows the real HAMK rover and track, with on-screen markers from the recording. The technical side panel has been omitted. It is an example of recorded physical feedback, not a simulator view or a required result for this introductory diagnostic.

After your own submission, use the **Physical lab** view in **Run** to review the recording. Read **Output** for printed values, errors and verification feedback. A program can finish without passing every task requirement: check the verification result as well as the video. Return to Moodle and refresh the activity to see the returned grade and completion state. If a result appears delayed, check the submission status before submitting again.

## Continue through the course

Return to Moodle and open **Test drive**. Always launch the next activity from Moodle so its grade is returned to the correct activity.

The course is continuously available and self-paced. Work through the six modules in order; the Sandbox is optional. The Remote Lab uses a **70% participation-certificate threshold**; check your progress and certificate status there.

Use the Moodle questions forum for course questions and Remote Lab **Helpdesk** for technical issues.
