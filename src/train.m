%% Initialize the datastores

if ispc
    cocoDirectory = 'V:\Groups\R1Q\MachineLearningDatasets\COCO\';
else
    cocoDirectory = '/home/mukhern1/Desktop/coco_dataset';
end

train_ds = COCODatastore(fullfile(cocoDirectory, 'annotations', 'instances_train2017.json')).remove_empty();
val_ds = COCODatastore(fullfile(cocoDirectory, 'annotations', 'instances_val2017.json')).remove_empty();

%% Setup the network and training options

% detector_data = load('yolov2ResNet50VehicleExample.mat');
detector_data = load('detectorResults.mat');
net = detector_data.detector.Network;

% % Generate 340 channels to support 80 classes: numAnchors*(5+numClasses)
% replacementConv = convolution2dLayer([1 1],340, 'Name', net.Layers(end-2).Name);
layers = net.Layers;
conns = net.Connections;
% layers(end-2) = replacementConv;
net = createLgraphUsingConnections(layers, conns);

options = trainingOptions('sgdm', ...
    'InitialLearnRate', 0.001, ...
    'Verbose', true, ...
    'MiniBatchSize', 64, ...
    'MaxEpochs', 12, ...
    'LearnRateSchedule', 'piecewise', ...
    'LearnRateDropPeriod', 6, ...
    'ResetInputNormalization', false, ...
    'DispatchInBackground', false, ...
    'Shuffle', 'every-epoch', ...
    'Verbose', true, ...
    'VerboseFrequency', 100, ...
    'Plots', 'none', ...
    'CheckpointPath', './checkpoints');

%% Train

[detector,info] = trainYOLOv2ObjectDetector(train_ds,net,options);
save -mat detectorResults_new.mat detector info

%% Validation

val_results = validateDetector(val_ds, detector);