# ROS1 package

Package was written in Python3

## Dependencies

```bash
# libraries required for this software pipeline
torch         # PyTorch v1.8.0
torchvision   # torchvision 0.9.0

# installation varies from architecture.
# x_86 platform : https://pytorch.org/

# Jetson Arm64
#  PyTorch v1.8.0:
# JetPack 4.4 (L4T R32.4.3) / JetPack 4.4.1 (L4T R32.4.4) / JetPack 4.5 (L4T R32.5.0) / JetPack 4.5.1 (L4T R32.5.1) / JetPack 4.6 (L4T R32.6.1)


```

Detailed Documentation:  
 For complete instructions, see the [Confluence configuration page](https://confluence.xrcs.jhuapl.edu/confluence/pages/viewpage.action?pageId=78218399)


### Training Models 

The trained model (weights) can be downloaded from the following link:  
https://confluence.xrcs.jhuapl.edu/confluence/display/SLAMR01/Inference+Released+Weights  


## Quick Testing  

```bash

#
# Note: if you are running stand-alone, you need to copy the CNN weights.
#        For actual deployment use Package Instruction bellow.
#

# 
cd <catkin_ws>
catkin_make

#------------------------------
# Run demo
#------------------------------
# window 1: run ROS communications hub
roscore

# window 2: run segmentation server
cd <catkin_ws> 
source ./devel/setup.bash
rosrun objectrecognition objectrecognition_node.py

# window 3: run test client
cd <catkin_ws> 
source ./devel/setup.bash
rosrun objectrecognition example_client.py src/objectrecognition/example_data/ADE_val_00000035.jpg result.png
```

### objectrecognition_node.py

When run, this node advertises a service under `objectrecognition/segmentation` that will run an image through a segmentation model.

### example_client.py

This client requires an image path as input, reads the corresponding image and submits it to the `objectrecognition/segmentation` service.  Optionally this client can also save the resulting segmentation to disk.

## ROS Instructions

