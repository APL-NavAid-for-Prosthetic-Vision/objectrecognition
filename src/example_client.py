#!/usr/bin/env python

import rospy
import cv2
from cv_bridge import CvBridge, CvBridgeError
from objectrecognition.srv import *

SERVICE_NAME = '/objectrecognition/segmentation'

def segmentation_client(image_path):
    bridge = CvBridge()
    rospy.wait_for_service(SERVICE_NAME)
    output_img = None

    try:
        segsrv = rospy.ServiceProxy(SERVICE_NAME, SegmentImage)
        response = segsrv(bridge.cv2_to_imgmsg(cv2.imread(image_path), encoding='passthrough'))
        output_img = bridge.imgmsg_to_cv2(response.output)
        print('Received response')
    except rospy.ServiceException as e:
        print(f'Service call failed: {e}')

    return output_img


if __name__ == '__main__':
    assert len(sys.argv) > 1, '\nUsage:\n%s input_file [output_file]' % sys.argv[0]
    image_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None

    rospy.init_node('example_client', anonymous=True)
    
    print(f'Calling service with image_path = {image_path}')
    output_img = segmentation_client(image_path)

    if (output_path is not None) and (output_img is not None):
        cv2.imwrite(output_path, output_img)
        print('saved result to: %s' % output_path)
