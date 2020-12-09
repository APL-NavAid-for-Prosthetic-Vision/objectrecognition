#!/usr/bin/env python
import rospy
import rospkg
import os
from cv_bridge import CvBridge, CvBridgeError
from objectrecognition.srv import *
from sensor_msgs.msg import Image
from sensor_msgs.msg import CameraInfo
from std_msgs.msg import Header
import numpy as np

#parameters
NODE_NAME = 'objectrecognition'
SERVICE_NAME = 'segmentation'

class objectrecognition_node:

    def __init__(self):
        # Initialize class for converting images as well as the depth image subscriber
        rospy.loginfo('Initializing %s node...', NODE_NAME)
        self.bridge = CvBridge()

        # Advertise the pixels_to_world service
        full_service_name = NODE_NAME + '/' + SERVICE_NAME
        rospy.loginfo('Creating service at: %s', full_service_name)
        self.service = rospy.Service(full_service_name, SegmentImage, self.segmentImageCallback)

    # This function gets called whenever someone makes a service call
    def segmentImageCallback(self, req):
        input_img = self.bridge.imgmsg_to_cv2(req.image)
        
        # Initialize output data
        output = SegmentImageResponse()
        output = self.bridge.cv2_to_imgmsg(input_img, encoding='passthrough')
        
        return output
    
def main():
    # Initialize ROS node
    rospy.init_node(NODE_NAME, anonymous=False)
    
    # Initialize object that will advertise the service
    node = objectrecognition_node()

    # Can probably remove this once we know how fast things run
    rate_mgr = rospy.Rate(30)  # Hz

    # Just loop until we're asked to shutdown
    while not rospy.is_shutdown():
        rospy.spin()
        rate_mgr.sleep()

if __name__ == '__main__':
    main()
