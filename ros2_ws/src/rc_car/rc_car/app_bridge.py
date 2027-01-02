import json
import socket
import time

import rclpy
from ackermann_msgs.msg import AckermannDriveStamped
from rclpy.node import Node

class AppBridge(Node):
    def __init__(self):
        super().__init__('app_bridge')
        
        # Setup the socket
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM) # Creates the UDP Socket
        self.sock.bind(('0.0.0.0', 5005)) # '0.0.0.0' tells the Pi to accept traffic from all connections, '5005' is the socket
        self.sock.setblocking(False) # Makes node not freeze when a packet is missed
        
        # Starting values =0 because car starts stationary
        self.throttle = 0.0
        self.steering = 0.0
        self.max_speed = 0.0
        self.max_steering = 0.0
        self.last_packet = 0.0
        
        self.pub = self.create_publisher(AckermannDriveStamped, 'cmd_vel', 10) # Creates the publisher for the movement command
        self.create_timer(0.02, self.update) # Runs AppBridge.update() 20 times per senond
        
    def update(self):
        # Loop that goes until the most current message has been read
        while True:
            try:
                data, _ = self.sock.recvfrom(1024) # Reads a packet of up to 1024 bytes
            except BlockingIOError:
                break
        
            # Turn the packet back into a command
            try:
                packet = json.loads(data)
                throttle = float(packet['throttle'])
                steering = float(packet['steering'])
                max_speed = float(packet['max_speed'])
                max_steering = float(packet['max_'])
                e_stop = bool(packet['e_stop'])
            except (ValueError, KeyError, TypeError):
                continue
        
            # Update the actual values for throttle and setting
            self.throttle = 0.0 if e_stop else max(-1, min(1, throttle)) # Bounds throttle to -1 to 1 regardless of what 'throttle' holds
            self.steering = max(-1, min(1, steering)) # Bounds the steering to -1 to 1 regardless of what 'steering' holds
            self.max_speed = max_speed
            self.max_steering = max_steering
            self.last_packet = time.monotonic() # Safe way of keeping time

        # Checks if a packet has arrived in the last 0.2s, otherwise break
        if time.monotonic() - self.last_packet > 0.2:
            self.throttle = 0.0
        
        # Create the message
        msg = AckermannDriveStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.drive.speed = self.throttle * self.max_speed
        msg.drive.steering_angle = self.steering * self.max_steering
        self.pub.publish(msg)

        