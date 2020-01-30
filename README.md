# ROS2 package for NIH SLAM R01 object recognition

This package contains nodes and related tools for performing object recognition as part of the NIH R01 SLAM effort.

## Dependencies

* MATLAB R2019b or later (compiling the DNN model)

## Installation instructions

```
cd ~/ros2_ws/src
git clone https://bitbucket.xrcs.jhuapl.edu/scm/slamr01/objectrecognition.git
cd ~/ros2_ws
colcon build
. install/setup.bash
```

## Running the recognition node (local)

This node tries to directly access a local camera device and process the video feed. Resulting detections, in the form of annotated images and a JSON string, are published.

```
ros2 run objectrecognition recognition_local
```

## Running the relay node

This node receives detection information in JSON form over TCP and publishes it.

```
ros2 run objectrecognition relay
```