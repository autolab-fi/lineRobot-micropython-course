---
index: 24
module: module_4
task: color_classification
previous: color_sensor_basics
next: concept_of_error
---

# Mission 4.4 Color Classification

**Completion:** Pass **Verify on robot**. The simulator is available for practice.

## Objective
Learn how to process raw sensor data, understand color normalization, and write a custom Python function to classify RGB values into human-readable colors.

![Intermediate](https://img.shields.io/badge/Difficulty-Intermediate-orange)

## Introduction
In the previous mission, your rover successfully scanned the terrain and printed raw RGB (Red, Green, Blue) values. However, raw numbers are hard for humans to read, and even harder for a robot to use for making decisions.

If we want the rover to say "I found Green!" instead of "R:165 G:174 B:142", we need to teach its brain how to interpret those numbers.

## Theory

### 1. The Illumination Problem
You might think we can just say: `if r > 150: print("Red")`. But there is a huge problem: **lighting changes**.
If the rover drives into a shadow, the raw values for *all* colors will drop. The sensor might read `R:80 G:20 B:20`. The red value is low (80), but the object is still clearly red!

To fix this, we don't look at the raw numbers. We look at the **proportions** (ratios).

### 2. Normalizing Data
To find the true color, we calculate what percentage of the total light belongs to each color. This is called **data normalization**.
1. First, we find the total amount of light: `total = r + g + b`
2. Then, we divide each color by the total: `r_ratio = r / total`

If `r_ratio` is `0.5`, it means 50% of all the light reflecting off the ground is red. This proportion stays the same whether the rover is in bright sunlight or deep shadow!

**The Golden Rule of Normalization:** Because we are dividing by the total, the sum of your ratios (`r_ratio + g_ratio + b_ratio`) will **always equal exactly 1.0 (100%)**.

### 3. Creating a Custom Function
We will package this math into a custom **function**. A function is a reusable block of code that takes inputs, processes them, and `returns` an output.

```python
def detect_color_name(r, g, b):
    # Math goes here
    return "Red" # The output
```

## Assignment
Your task is to upgrade your Linear Scanner from the previous mission. You will create a custom Python function that uses math to convert raw RGB data into a specific color name ("Red", "Green", or "Floor"), and then apply it to your scanning loop.

**⚠️ WARNING: The Illumination Trap!** The grey lunar floor under the lab lights might reflect more red light than you expect (sometimes over 40% of the total light).
* Do not just guess the numbers!
* Look at the raw data logs from your Mission 4.3 scan and use a calculator to find the exact `r_ratio` of the floor versus the Red zone.
* Set your `if r_ratio > ___` threshold high enough to ignore the floor, but low enough to detect the real Red zone.

**Requirements:**
1. Set up the hardware: Initialize the `Robot` and the `tcs3472` color sensor on the I2C bus.
2. Complete the `detect_color_name(r, g, b)` function:
    * Math: Calculate the `total` light, and then divide each color by the total to find `r_ratio`, `g_ratio`, and `b_ratio`.
    * Complete the `if/elif` branches. Start with `r_ratio > 0.50` for red and `g_ratio > 0.40` for green. Compare those thresholds with your measurements from Mission 4.3. On the grey floor, red can account for 48% of the total, so a threshold of 0.45 can label the floor as red.
3. Build the Smart Scanner: Add your previous scanning loop from Mission 4.3 below the function, add small changes inside the loop:
    * Call the function: after reading the `r, g, b` values, pass them into your new function: `color_name = detect_color_name(r, g, b)`.
    * Keep the six readings and five 13 cm movements at 40% speed from Mission 4.3, including the sensor settling delays. Read the starting green zone, the lunar floor and the red zone; do not move after the last reading.
    * Print: Output the final color name and the raw values using an f-string: `Scan - {color_name} (Raw: R:{r} G:{g} B:{b})`.


## Conclusion
Congratulations! You have successfully built a color classification algorithm. Your rover can now adapt to the lighting conditions and accurately identify the "Red" and "Green" zones while ignoring the background noise of the lunar floor.

> **Important:** Save your completed `detect_color_name(r, g, b)` function. You will reuse this function in later missions that combine color scanning with line tracking.
