---
index: 27
module: module_5
task: concept_of_error
previous: color_classification
next: upgraded_relay_controller
walkthrough: error-sweep
---

# The Concept of Error

Map a fracture in the rock. Turn the rover in small steps and count how often the black line appears to its **right**. Repeat the survey 30 cm further along the line.

## Read the sign

`position = octoliner.track_line()` estimates where the line is across the eight sensors. Negative means left, zero means centred and positive means right. The values come in steps from −1 to +1. An unrecognised pattern can repeat the last estimate.

A turn to the left can put the line on the right. Count **readings**, even when a value repeats. For example, −0.5, 0, +0.25, +0.25, 0 gives **2**.

## Your task

1. Inside `diagnostic_sweep`, replace `return` with your code. Start `right_count` at zero **once per sweep**.
2. Write `for i in range(5):`. Each time, call `scan_step(speed_left, speed_right)` to turn briefly and stop. Read the position, then use `print("Error:", position)`.
3. Add one to the counter only if the position is strictly positive. End **every** iteration with `time.sleep(0.4)`. After the loop, use `print("Right:", right_count)`. Keep the return motion below it.
4. At the bottom, call `diagnostic_sweep(-15, 15)`, drive with `robot.move_forward_distance(30)`, then call `diagnostic_sweep(15, -15)`.

**Check your log.** Expect two groups of five errors, each followed by a count from 0 to 5. The two counts may differ.

**Completion:** Pass **Check in simulator** or **Verify on robot**.
