import json
import socket
import time

import rclpy
from geometry_msgs.msg import TwistStamped
from rclpy.node import Node

class app_bridge():
    def __init__(self):
        super().__init__('app_bridge')
        
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        
        