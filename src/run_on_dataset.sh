#!/bin/bash
#
# Don't forget to activate the environment (as needed).
# e.g. 'conda activate ros'
#
# For more comprehensive testing, please see the 'simulation' module.

#DATASET="ADE150_Validation"
DATASET="TestVideo"
echo $DATASET

#-------------------------------------------------------------------------------
# Video clip
if [[ $DATASET = "TestVideo" ]]
then
python semantic_seg.py  \
    NONE \
    /home/pekalmj2/Desktop/deptShare/RQC/Projects/NIH_SLAM_R01/data/webcam_front_hall.mp4 \
    webcam_front_hall_est.p
fi

#-------------------------------------------------------------------------------
# ADE validation set
if [[ $DATASET = "ADE150_Validation" ]]
then
python semantic_seg.py  \
    ADE150 \
    ~/Documents/Projects/semantic-segmentation-pytorch/data/ADEChallengeData2016/images/validation \
    ~/Documents/Projects/semantic-segmentation-pytorch/data/ADEChallengeData2016/annotations/validation \
    500
fi
