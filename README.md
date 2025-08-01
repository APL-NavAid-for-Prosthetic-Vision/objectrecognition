Johns Hopkins University Applied Physics Laboratory
©2025 The Johns Hopkins University Applied Physics Laboratory LLC

Portions of the code are Copyright (c) MIT CSAIL (for mit-semseg code acquired from https://pypi.org/project/mit-semseg/#files and included herein at path src/mit_semseg).

# ROS1 package

Package was written in Python3.8

## Dependencies

```bash
# libraries required for this software pipeline
torch         # PyTorch v1.12.0
torchvision   # torchvision 0.13.0

# installation varies from architecture.
# x_86 platform : https://pytorch.org/

# Jetson Arm64
#  PyTorch v1.12.0 
# JetPack 5.0 (L4T R34.1.0) / JetPack 5.0.1 (L4T R34.1.1) / JetPack 5.0.2 (L4T R35.1.0) - Python 3.8
# for instruction from nvidia forum : https://forums.developer.nvidia.com/t/pytorch-for-jetson/72048
# Download wheel file from nvidia forum
sudo apt-get install python3-pip libopenblas-base libopenmpi-dev libomp-dev
python3 -m pip install Cython
python3 -m pip install numpy
# assuming the downloaded file is its current directory.
python3 -m pip install torch-1.12.0a0+2c916ef.nv22.3-cp38-cp38-linux_aarch64.whl

# torchvision v0.13.0
# built from source 
sudo apt-get install libjpeg-dev zlib1g-dev libpython3-dev libavcodec-dev libavformat-dev libswscale-dev
# replace <version> with actual version: v0.13.0
git clone --branch <version> https://github.com/pytorch/vision torchvision
cd torchvision
export BUILD_VERSION=0.x.0  # where 0.x.0 is the torchvision version
python3 setup.py install --user


# -----------------------------------------------
# Verify it has been installed correctly
#  test from user's base directory ~/

$ python3
>>> import torch
>>> print(torch.__version__)
>>> print('CUDA available: ' + str(torch.cuda.is_available()))
>>> print('cuDNN version: ' + str(torch.backends.cudnn.version()))
>>> a = torch.cuda.FloatTensor(2).zero_()
>>> print('Tensor a = ' + str(a))
>>> b = torch.randn(2).cuda()
>>> print('Tensor b = ' + str(b))
>>> c = a + b
>>> print('Tensor c = ' + str(c))

>>> import torchvision
>>> print(torchvision.__version__)

```

Detailed Documentation:  
 For complete instructions, see the [Confluence configuration page](https://confluence.xrcs.jhuapl.edu/confluence/pages/viewpage.action?pageId=78218399)


### Training Models 

The trained model (weights) can be downloaded from the following link:  
https://confluence.xrcs.jhuapl.edu/confluence/display/SLAMR01/Inference+Released+Weights  

## ROS Installation 

```bash
# 
cd <catkin_ws>
catkin build objectrecognition

```

## Quick Testing  

```bash

# weights need to be place in the ckpt folder for the following test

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

# Acknowledgements

Research reported in this publication was supported by the National Eye Institute of the National Institutes of Health under Award Number R01EY029741. The content is solely the responsibility of the authors and does not necessarily represent the official views of the National Institutes of Health.
