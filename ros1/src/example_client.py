#!/usr/bin/env python

import rospy
import cv2
from cv_bridge import CvBridge, CvBridgeError
from objectrecognition.srv import *

SERVICE_NAME = '/objectrecognition/segmentation'

def segmentation_client(image_path):
    bridge = CvBridge()
    rospy.wait_for_service(SERVICE_NAME)
    try:
        segsrv = rospy.ServiceProxy(SERVICE_NAME, SegmentImage)
        response = segsrv(bridge.cv2_to_imgmsg(cv2.imread(image_path), encoding='passthrough'))
        print('Received response')
        # Uncomment to save the output
        #output_img = bridge.imgmsg_to_cv2(response.output)
        #cv2.imwrite('tmp.png', output_img)
    except rospy.ServiceException as e:
        print(f'Service call failed: {e}')
        
if __name__ == '__main__':
    if len(sys.argv) == 2:
        image_path = sys.argv[1]

    rospy.init_node('example_client', anonymous=True)
    
    print(f'Calling service with image_path = {image_path}')
    print(segmentation_client(image_path))
