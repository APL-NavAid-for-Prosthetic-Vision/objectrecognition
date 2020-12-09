# ROS1 package

## Installation instructions

```bash
# Copy code to your catkin workspace
cp -R objectrecognition/ros1 <catkin_ws>/src/objectrecognition
# Run catkin make
catkin_make
# Source the develop setup.bash
source <catkin_ws>/devel/setup.bash
# Run the objectrecognition node
rosrun objectrecognition objectrecognition_node.py
```

## objectrecognition_node.py

When run, this node advertises a service under `objectrecognition/segmentation` that will run an image through a segmentation model.

## example_client.py

This client requires an image path as input, reads the corresponding image and submits it to the `objectrecognition/segmentation` service.