# Copyright 2016 Open Source Robotics Foundation, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import socket
import re

import rclpy
from rclpy.node import Node

from std_msgs.msg import String


class RecognitionRelay(Node):

    def __init__(self):
        super().__init__('objectRecognitionRelay', namespace='objectRecognition')
        
        self.publisher_ = self.create_publisher(String, 'detections', 10)
        
        # Setup our TCP socket
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.bind(('', 5858))
        self.socket.listen(1)
        
        self.buffer = b''


    def run(self):
        while True:
            pair = self.socket.accept()
            if pair is not None:
                connection, addr = pair
                
                while True:
                    data = connection.recv(1024)
                    if not data:
                        break
                    self.decode_and_process(data)
    
    def decode_and_process(self, data):
        self.buffer += data
        decoded = self.buffer.decode('utf-8')
        match = re.search('<(\d+)>', decoded)
        if match is not None:
            num_bytes = int(match.groups()[0])
            end_idx = match.end()
            cropped_buffer = self.buffer[end_idx:]
            if len(cropped_buffer) >= num_bytes:
                msg = cropped_buffer[:num_bytes]
                self.buffer = cropped_buffer[num_bytes:]
                self.publish_message(msg.decode('utf-8'))


    def publish_message(self, data):
        msg = String()
        msg.data = '{}'.format(data)
        self.publisher_.publish(msg)
        #self.get_logger().info('Publishing: "{}"'.format(msg.data))


def main(args=None):
    rclpy.init(args=args)

    recognition_relay = RecognitionRelay()
    recognition_relay.run()

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    recognition_relay.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()