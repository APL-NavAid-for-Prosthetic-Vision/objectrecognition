# ROS1 package

## Dependencies

See [requirements.txt](requirements.txt). Essentially the usual suspects (PyTorch, Torchvision, opencv etc.).  It is probably best to install everything (including ROS) as a conda package.  For complete instructions, see the [Confluence configuration page](https://confluence.xrcs.jhuapl.edu/confluence/pages/viewpage.action?pageId=78218399)


## Installation & Quick Start

```bash
# Note: if you are using conda environments to manage packages then be
#       sure to initialize each window/session as follows:
conda activate <conda_env> 
#
#------------------------------
# Create the ROS workspace
#------------------------------
mkdir -p <catkin_ws>/src/objectrecognition
# Next line assumes you are running from within this directory!
cp -R ./* <catkin_ws>/src/objectrecognition
#
# Note: if you are running stand-alone, you need to copy the CNN
#       weights as shown below.  For actual deployment, Nico 
#       has incoporated the weights path as a ROS parameter and
#       weights should be placed in TBD directory instead.
#
cd <catkin_ws>/src/objectrecognition/ckpt
./get_weights.sh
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

## objectrecognition_node.py

When run, this node advertises a service under `objectrecognition/segmentation` that will run an image through a segmentation model.

## example_client.py

This client requires an image path as input, reads the corresponding image and submits it to the `objectrecognition/segmentation` service.  Optionally this client can also save the resulting segmentation to disk.
