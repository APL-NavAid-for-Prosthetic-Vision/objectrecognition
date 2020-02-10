function validateDetector(val_ds, detector)
%VALIDATEDETECTOR Validate detector performance

val_ds.reset();
val_results = detector.detect(val_ds);
image_ids = val_ds.IDSubset;
image_idx = 1;

% Get list of all categories and IDs
all_categories = val_ds.cocoAPI.data.categories;

% Write to JSON file
results_json = [];
while val_ds.hasdata()
    image_id = val_ds.IDSubset(val_ds.CurrentFileIndex-1);
    curr_boxes = val_results.Boxes{image_idx};
    curr_labels = val_results.Labels{image_idx};
    curr_scores = val_results.Scores{image_idx};
    for image_result_idx = 1:size(curr_boxes,1)
        curr_box = curr_boxes(image_result_idx,:);
        category_id = all_categories(strcmp({all_categories.name}, string(curr_labels(image_result_idx)))).id;
        score = curr_scores(image_result_idx);
        curr_result.image_id = image_id;
        curr_result.category_id = category_id;
        curr_result.bbox = curr_box;
        curr_result.score = score;
        results_json = cat(1, results_json, curr_result);
    end
    image_idx = image_idx + 1;
end
results_json = jsonencode(results_json);
resFile = [tempname '.json'];
fid = fopen(resFile, 'w');
fprintf(fid, '%s', results_json);
fclose(fid);

% Load results
cocoDt = val_ds.cocoAPI.loadRes(resFile);

%% run COCO evaluation code (see CocoEval.m)
cocoEval = CocoEval(val_ds.cocoAPI, cocoDt, 'bbox');
cocoEval.params.imgIds = image_ids;
cocoEval.evaluate();
cocoEval.accumulate();
cocoEval.summarize();

% Remove our temporary results file
delete(resFile);

end

