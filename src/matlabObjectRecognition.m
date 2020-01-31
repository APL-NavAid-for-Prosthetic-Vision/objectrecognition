function detections = matlabObjectRecognition(img)

% Preconditioning statements for codegen
assert(isa(img, 'uint8'));
assert(all(size(img) == [224 224 3]));

persistent yolov2Obj

if isempty(yolov2Obj)
    yolov2Obj = coder.loadDeepLearningNetwork('yolov2ResNet50VehicleExample.mat');
end

[bboxes,~,labels] = yolov2Obj.detect(img,'Threshold',0.5);

% Annotate detections in the image.
if ~isempty(labels)
    annotatedImg = insertObjectAnnotation(img,'rectangle',bboxes,labels);
else
    annotatedImg = img;
end

% Display image.
if coder.target('MATLAB')
    imagesc(annotatedImg);
end

% Write out the detections
detections.img = annotatedImg;
detections.json = detectorJsonEncode(bboxes, labels);

end