#!/usr/bin/env python
""" 
  ROS semantic segmentation node.
"""

import os
import time
import numpy as np
import cv2

import rospy
import rospkg

from cv_bridge import CvBridge, CvBridgeError
from objectrecognition.srv import *
from sensor_msgs.msg import Image
from sensor_msgs.msg import CameraInfo
from std_msgs.msg import Header

from semantic_seg import InteriorSceneSegmentation

#from IPython.core.debugger import set_trace



# ROS parameters
NODE_NAME = 'objectrecognition'
SERVICE_NAME = 'segmentation'


class objectrecognition_node(InteriorSceneSegmentation):

    def __init__(self):
        rp = rospkg.RosPack()
        base_dir = rospy.get_param("~model_ckpt", os.path.join(rp.get_path(NODE_NAME),"ckpt"))
        rospy.loginfo('loading model weights from: %s' % base_dir)
        img_rows = rospy.get_param("~img_rows", 480)

        InteriorSceneSegmentation.__init__(self, base_dir, img_rows)

        rospy.loginfo('Initializing %s node...', NODE_NAME)
        self.bridge = CvBridge()

        # Advertise the pixels_to_world service
        full_service_name = NODE_NAME + '/' + SERVICE_NAME
        rospy.loginfo('Creating service at: %s', full_service_name)
        self.service = rospy.Service(full_service_name, SegmentImage, self.segmentImageCallback)



    # This function gets called whenever someone makes a service call
    def segmentImageCallback(self, req):
        # TODO: do we need to check / take steps if throughput is
        #       less than anticipated (e.g. flush queue, skip images, etc.)
        tic = time.time()

        input_img = self.bridge.imgmsg_to_cv2(req.image)

        # Preprocess - assuming input is an RGB image
        output_img = self.predict(input_img, num_mc=1)['y_hat']

        # Initialize output data
        output = SegmentImageResponse()
        output = self.bridge.cv2_to_imgmsg(output_img, encoding='passthrough')

        elapsed = time.time() - tic
        rospy.loginfo('processed image in %0.2e sec.' % elapsed)
        
        return output
   


def main():
    # Initialize ROS node
    rospy.init_node(NODE_NAME, anonymous=False)

    # Initialize object that will advertise the service
    node = objectrecognition_node()

    # Can probably remove once we know how fast things run
    rate_mgr = rospy.Rate(30)  # Hz

    # Just loop until we're asked to shutdown
    while not rospy.is_shutdown():
        rospy.spin()
        rate_mgr.sleep()


if __name__ == '__main__':
    main()
