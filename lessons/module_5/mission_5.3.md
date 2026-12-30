---
index: 29
module: module_5
task: proportional_control
previous: upgraded_relay_controller
next: adaptive_speed
walkthrough: steering
---

# Proportional Control

Guide the rover around one full lap. A small error needs a gentle turn. A larger error needs a sharper turn.

## How steering works

`octoliner.track_line()` returns a signed position. Positive means right. The supplied `steer(position)` changes the motor commands in opposite directions.

```python
correction = kp * position
left_speed = int(base_speed + correction)
right_speed = int(base_speed - correction)
```

With `base_speed = 20`, `kp = 25` and position +0.5, the left motor gets **32** and the right gets **7**. The rover turns right.

## Can we still see the line?

The position can repeat when the line disappears. Check the strongest raw reading with `max(sensor_array)`. Below 700, all eight signals are weak. At 700 or above, reset the counter. Two weak readings, one good reading and three weak readings leave the counter at **3**.

## Your task

1. Set `lost_readings` to zero before your own `while True:` loop.
2. Each time, read `sensor_array = octoliner.analog_read_all()`, wait with `time.sleep(0.01)`, then read `position = octoliner.track_line()`.
3. If `max(sensor_array) < 700`, add one to the counter. On the fifth consecutive weak reading, call `robot.stop()`, use `print("Lost:", lost_readings)` and `break`. Skip steering during weak readings.
4. Otherwise, reset the counter to zero and call `steer(position)`. Put `time.sleep(0.01)` at the bottom of the loop, outside both branches.

**Finish.** Follow **1 → 2 → 3 → 4 → 1**. Point 1 marks both start and finish. Yellow marks the next target. Return to 1 after point 4 to finish. The four markers guide your lap. The score still uses three route checks, so 3/3 means a full lap. The log samples the requested left and right speeds. You do not need to lose the line to finish.

**Completion:** Pass **Check in simulator** or **Verify on robot**.
