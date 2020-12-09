#!/usr/bin/env python
import os
import numpy as np
import torch
import cv2
import albumentations as A
from albumentations.pytorch import ToTensorV2

import rospy
import rospkg

from cv_bridge import CvBridge, CvBridgeError
from objectrecognition.srv import *
from sensor_msgs.msg import Image
from sensor_msgs.msg import CameraInfo
from std_msgs.msg import Header

#from IPython.core.debugger import set_trace

#parameters
NODE_NAME = 'objectrecognition'
SERVICE_NAME = 'segmentation'

class objectrecognition_node:

    def __init__(self):
        # Initialize image transformations
        transform_list = [A.Resize(224,224), A.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]), ToTensorV2()]
        self.transform = A.Compose(transform_list)

        # Initialize the segmentation model
        self.model = torch.hub.load('pytorch/vision:v0.6.0', 'deeplabv3_resnet101', pretrained=True)
        self.model.eval()

        if torch.cuda.is_available():
            self.model = self.model.to('cuda')
        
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

        # Convert from BGR to RGB
        input_img = cv2.cvtColor(input_img, cv2.COLOR_BGR2RGB)
        input_img = self.transform(image=input_img)
        # Unsqueeze to represent a batch of 1
        input_img = input_img['image'].unsqueeze(0)

        if torch.cuda.is_available():
            input_img = input_img.to('cuda')

        # Process image, take argmax of classes
        with torch.no_grad():
            output_img = self.model(input_img)['out'][0].argmax(0)

        # Convert to numpy
        output_img = output_img.cpu().numpy().astype('uint8')
        
        # Initialize output data
        output = SegmentImageResponse()
        output = self.bridge.cv2_to_imgmsg(output_img, encoding='passthrough')
        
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
