function jsonString = detectorJsonEncode(bboxes, labels)
%DETECTORJSONENCODE Encode detections as a JSON

if ~isempty(labels)
    bboxStrings = {};
    labelStrings = {};
    for row_idx = 1:size(bboxes,1)
        bboxStrings{end + 1} = sprintf('[%f,%f,%f,%f],', bboxes(row_idx,1), bboxes(row_idx,2), bboxes(row_idx,3), bboxes(row_idx,4));
        labelStrings{end + 1} = sprintf('"%s",', labels{row_idx});
    end
    bboxString = strjoin(bboxStrings, '');
    labelString = strjoin(labelStrings, '');
else
    bboxString = ' ';
    labelString = ' ';
end

jsonString = sprintf('{"bboxes":[%s],"labels":[%s]}', bboxString(1:end-1), labelString(1:end-1));
end

