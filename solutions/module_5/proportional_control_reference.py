import machine
import time
from lineRobot import Robot
from octoliner import Octoliner

robot = Robot()
i2c = machine.I2C(scl=machine.Pin(22), sda=machine.Pin(21), freq=100000)
octoliner = Octoliner()
octoliner.begin(i2c)
octoliner.set_sensitivity(245)

base_speed = 20
kp = 25

# Provided steering and display API
def steer(position):
    correction = kp * position
    left_speed = int(base_speed + correction)
    right_speed = int(base_speed - correction)
    robot.run_motors_speed(left_speed, right_speed)
    now = time.ticks_ms()
    if abs(now - display[0]) >= 300:
        print("Drive:", position, left_speed, right_speed)
        display[0] = now

display = [-300]

lost_readings = 0
while True:
    sensor_array = octoliner.analog_read_all()
    time.sleep(0.01)
    position = octoliner.track_line()
    if max(sensor_array) < 700:
        lost_readings += 1
        if lost_readings >= 5:
            robot.stop()
            print("Lost:", lost_readings)
            break
    else:
        lost_readings = 0
        steer(position)
    time.sleep(0.01)
