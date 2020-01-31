#!/usr/bin/env python

import cv2
import matlabObjectRecognition

import socket
import re

import rclpy
from rclpy.node import Node

from std_msgs.msg import String


class RecognitionLocal(Node):

    def __init__(self):
        super().__init__('objectrecognition_local', namespace='objectrecognition')
        
        self.publisher_ = self.create_publisher(String, 'detections', 10)
        
        self.cap = cv2.VideoCapture(0)


    def run(self):
        while True:
            ret, frame = self.cap.read()
            if ret:
                detections = matlabObjectRecognition.detect(frame)
                self.publish_message(detections['json'])
            else:
                print('Could not grab a frame!')
                break


    def publish_message(self, data):
        msg = String()
        msg.data = '{}'.format(data)
        self.publisher_.publish(msg)
        #self.get_logger().info('Publishing: "{}"'.format(msg.data))


def main(args=None):
    rclpy.init(args=args)

    recognition_relay = RecognitionLocal()
    recognition_relay.run()

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    recognition_relay.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()