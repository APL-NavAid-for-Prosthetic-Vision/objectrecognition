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