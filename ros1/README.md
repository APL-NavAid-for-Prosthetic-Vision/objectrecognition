# ROS1 package

## Dependencies

See [requirements.txt](requirements.txt). Essentially just PyTorch, Torchvision, and Albumentations. OpenCV should already be installed through ROS, although when you `pip install -U albumentations` it may update the version of OpenCV.

Also note that ths current version of this node uses the [DeepLabV3-ResNet101](https://pytorch.org/hub/pytorch_vision_deeplabv3_resnet101/) model from PyTorch Hub. If your Jetson has internet connectivity, it should automatically download the necessary files/weights. If not, you may need to download the files from an internet-connected machine and then manually copy them over. These files should be located in `~/.cache/torch`.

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