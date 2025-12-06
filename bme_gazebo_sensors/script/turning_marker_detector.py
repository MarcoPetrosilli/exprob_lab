#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from aruco_opencv_msgs.msg import ArucoDetection
import math
import time
from cv_bridge import CvBridge
import cv2
from sensor_msgs.msg import Image
import numpy as np

def quaternion_to_yaw(x, y, z, w):
    """Convert quaternion to yaw (rotation around Z axis)"""
    return math.atan2(2.0*(w*z + x*y), 1.0 - 2.0*(y*y + z*z))

class TurningMarkerDetector(Node):
    def __init__(self):
        super().__init__('scan_markers')
        self.markers = {}                                               # [id marker] = Robot's angle after detecting the marker
        self.centered_counts = {}                                       # [id_marker] = number of consecutive frames centered
        self.yaw = None                                                 # Current robot yaw orientation
        self.EXCPECTED_MARKERS = 5                                      # Number of markes expected
        self.REQUIRED_CONSECUTIVE = 3                                   # Number of consecutive frames to ensure the marker is centered
        self.bridge = CvBridge()
        self.cv_image = None                                            # Used to save the image already converted into a cv image
        self.header = None
        self.vel_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.image_pub = self.create_publisher(Image, 'camera/image_with_circle', 10)
        self.odom_sub = self.create_subscription(
            Odometry,
            '/odom',
            self.odom,
            100
        )
        '''self.markers_sub = self.create_subscription(
            ArucoDetection,
            '/aruco_detections',
            self.marker_detection,
            100
        )
        self.image_sub = self.create_subscription(                      # Subscriber to the original camera topic
            Image, 
            'camera/image', 
            self.image_callback, 
            10
        )'''

    def odom(self, msg):
        """Perform the robot yaw orientation"""
        q = msg.pose.pose.orientation
        self.yaw = quaternion_to_yaw(q.x, q.y, q.z, q.w)

    #def marker_detection(self, msg):

                
    #def image_callback(self, msg):
      
        

    def safe_publish(self, publisher, msg):
        """Publish twist only if context still valid"""
        try:
            if rclpy.ok():
                publisher.publish(msg)
        except Exception as e:
            self.get_logger().warning(f'Exception raised while publishing: {e}')
    
    def start_detection(self, angular_velocity):
        print('Detection STARTED')

        twist = Twist()
        twist.linear.x = 0.0
        twist.angular.z = angular_velocity
        self.get_logger().info(f'Rotation begin: speed={angular_velocity:.3f} rad/s')
        
        last_yaw = self.yaw
        cumulative_rotation = 0.0
        
        #twist.angular.z = angular_speed

        try:
            # Keep turning until the markers detected are five and he performed a whole 360°
            #while (len(self.markers) < self.EXCPECTED_MARKERS) or (cumulative_rotation < (2.0 * math.pi)):
            while True:
                self.safe_publish(self.vel_pub, twist)
                rclpy.spin_once(self, timeout_sec=0.05)
                print('Published angular velocity')
                #if DEBUG:
                #    cv2.waitKey(1)
                #if self.yaw is not None:
                #    delta = normalize_angle(self.yaw - last_yaw)
                #    cumulative_rotation += abs(delta)
                #    last_yaw = self.yaw
        except KeyboardInterrupt:
            self.get_logger().info('Interrupted during rotation.')
            return




def main(args=None):
    rclpy.init(args=args)
    node = TurningMarkerDetector()
    try:
        node.start_detection(angular_velocity=0.25)
    finally:
        try:
            node.destroy_node()
            print('Press the key "q" while the focus is on one of the pictures to quit the program')
            while True:
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'): 
                    break
            cv2.destroyAllWindows()
        except Exception:
            pass

        try:
            if rclpy.ok():
                rclpy.shutdown()
        except Exception:
            pass

if __name__ == '__main__':
    main()
