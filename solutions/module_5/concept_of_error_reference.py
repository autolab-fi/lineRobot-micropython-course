import machine
import time
from lineRobot import Robot
from octoliner import Octoliner

robot = Robot()
i2c = machine.I2C(scl=machine.Pin(22), sda=machine.Pin(21), freq=100000)
octoliner = Octoliner()
octoliner.begin(i2c)
octoliner.set_sensitivity(245)

def scan_step(left, right):
    robot.run_motors_speed(left, right)
    time.sleep(0.1)
    robot.stop()

def diagnostic_sweep(speed_left, speed_right):
    print("Starting sweep...")
    right_count = 0
    for i in range(5):
        scan_step(speed_left, speed_right)
        position = octoliner.track_line()
        print("Error:", position)
        if position > 0:
            right_count += 1
        time.sleep(0.4)
    print("Right:", right_count)

    print("Returning to center...")
    robot.run_motors_speed(-speed_left, -speed_right)
    time.sleep(0.4)
    robot.stop()
    print("Sweep complete.")

diagnostic_sweep(-15, 15)
robot.move_forward_distance(30)
diagnostic_sweep(15, -15)
