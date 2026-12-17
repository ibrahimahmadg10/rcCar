from machine import Pin, PWM
from time import sleep
import socket
import network
import rp2

# Initialize LED pin
led = machine.Pin('LED', machine.Pin.OUT)

# Create PWM objects for motors
ain1 = PWM(Pin(0))
ain2 = PWM(Pin(1))
bin1 = PWM(Pin(2))
bin2 = PWM(Pin(3))

# Set PWM frequency
freq = 1000
ain1.freq(freq)
ain2.freq(freq)
bin1.freq(freq)
bin2.freq(freq)

# Wi-Fi credentials
ssid = "EE-P8MXFQ"
password = "aF6VKbdLvmcU7Ehi"

def motor_a(speed):
    """Control left motor. Speed from -1.0 (backward) to 1.0 (forward)"""
    if speed > 0:
        duty = int(abs(speed) * 65535)
        ain1.duty_u16(0)
        ain2.duty_u16(duty)
    elif speed < 0:
        duty = int(abs(speed) * 65535)
        ain1.duty_u16(duty)
        ain2.duty_u16(0)
    else:
        ain1.duty_u16(0)
        ain2.duty_u16(0)

def motor_b(speed):
    """Control right motor. Speed from -1.0 (backward) to 1.0 (forward)"""
    if speed > 0:
        duty = int(abs(speed) * 65535)
        bin1.duty_u16(0)
        bin2.duty_u16(duty)
    elif speed < 0:
        duty = int(abs(speed) * 65535)
        bin1.duty_u16(duty)
        bin2.duty_u16(0)
    else:
        bin1.duty_u16(0)
        bin2.duty_u16(0)

def connect():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(ssid, password)
    print("Connecting to Wi-Fi...")
    while not wlan.isconnected():
        print("Waiting to connect")
        led.value(True)
        sleep(1)
        led.value(False)
        sleep(1)
    ip = wlan.ifconfig()[0]
    print(f'Connected on {ip}')
    wlan.config(pm = 0xa11140)
    led.value(True)
    return ip

# Connect to Wi-Fi
ip = connect()

# Setup socket server
addr = socket.getaddrinfo('0.0.0.0', 8080)[0][-1]
s1 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s1.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s1.bind(addr)
s1.listen(1)

print("Server listening on port 8080...")

while True:
    try:
        print("Waiting for connection...")
        cl, addr = s1.accept()
        print(f'Connection from {addr}')
        led.value(True)
        while True:
            data = cl.recv(1024)
            if not data:
                break
            rawCMD = data.strip()
            parts = rawCMD.decode().split(',')
            if len(parts) >= 2:
                left_y = float(parts[0])
                right_y = float(parts[1])
                motor_a(left_y)
                motor_b(right_y)
        cl.close()
        led.value(False)
    except Exception as e:
        print("Error:", e)
        led.value(False)