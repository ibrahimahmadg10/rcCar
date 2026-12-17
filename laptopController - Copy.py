import pygame
import socket
import sys
from time import sleep

def deadzone(v, threshold=0.05):
    if abs(v) < threshold:
        return 0.0
    return v
# Initialize pygame and joystick
pygame.init()
pygame.joystick.init()
ip_addr = "192.168.1.58"
clientsocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
clientsocket.settimeout(5)
clientsocket.connect((ip_addr, 8080))

# Get the first controller
if pygame.joystick.get_count() > 0:
    joystick = pygame.joystick.Joystick(0)
    joystick.init()
    
    print(f"Controller: {joystick.get_name()}")
    
    # Read controller input
    while True:
        pygame.event.pump()
        
        # Get axis values (-1.0 to 1.0)
        
        left_y = deadzone(joystick.get_axis(1))
        right_y = deadzone(joystick.get_axis(3))
        
        # Get button states
        cmdl = str(left_y).encode()
        cmdr = str(right_y).encode()
        msg = (cmdl + b',' + cmdr + b'\n')
        clientsocket.send(msg)
        print(msg)
        sleep(0.01)