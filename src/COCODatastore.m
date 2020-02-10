classdef COCODatastore < matlab.io.Datastore & ...
        matlab.io.datastore.Partitionable & ...
        matlab.io.datastore.Shuffleable
    %COCODATASTORE Handles loading COCO data
    
    properties(SetAccess = protected)
        %NumObservations - The total number of observations contained
        % within the datastore. This number of observations is the length
        % of one training epoch.
        NumObservations
    end
    
    properties(SetAccess = private)
        topDirectory
        cocoAPI
        CurrentFileIndex = 1
        IDSubset
    end
    
    methods
        function currds = COCODatastore(annotationFilename, augmentationsEnabled)
            %COCODATASTORE Construct an instance of this class
            %   Detailed explanation goes here
            
            if nargin < 2 || isempty(augmentationsEnabled)
                augmentationsEnabled = true;
            end
            
            currds.topDirectory = fileparts(fileparts(annotationFilename));
            currds.cocoAPI = CocoApi(annotationFilename);
            currds.IDSubset = currds.cocoAPI.getImgIds();
        end
        
        function [data, info] = read(currds)
            img_id = currds.IDSubset(currds.CurrentFileIndex);
            
            img_info = currds.cocoAPI.loadImgs(img_id);
            [~, data_subdir, ~] = fileparts(fileparts(img_info.coco_url)); 
            
            img_filename = fullfile(currds.topDirectory, data_subdir, img_info.file_name);
            img = imread(img_filename);
            if size(img,3) == 1
                img = repmat(img, [1 1 3]);
            end
            %img = imresize(img, [224 224]);
            
            % Get annotations
            ann_ids = currds.cocoAPI.getAnnIds('imgIds', img_id);
            anns = currds.cocoAPI.loadAnns(ann_ids);
            bboxes = cat(1, anns.bbox);
            if ~isempty(bboxes)
                % Convert to 1-index
                bboxes(:,1) = bboxes(:,1)+1;
                bboxes(:,2) = bboxes(:,2)+1;
                bboxes = round(bboxes);
                bboxes(bboxes(:,3) < 1,3) = 1;
                bboxes(bboxes(:,4) < 1,4) = 1;
                oversize_x = (bboxes(:,1) + bboxes(:,3)) > size(img,2);
                oversize_y = (bboxes(:,2) + bboxes(:,4)) > size(img,1);
                bboxes(oversize_x,3) = size(img,2) - bboxes(oversize_x,1);
                bboxes(oversize_y,4) = size(img,1) - bboxes(oversize_y,2);
            end
            
            labels = categorical({currds.cocoAPI.loadCats([anns.category_id]).name}', {currds.cocoAPI.data.categories.name});
            
            data = {img, bboxes, labels};
            info.CurrentFileIndex = currds.CurrentFileIndex;
            info.Filename = img_filename;
            currds.CurrentFileIndex = currds.CurrentFileIndex + 1;
        end
        
        function val = get.NumObservations(currds)
            val = numel(currds.IDSubset);
        end
        
        function tf = hasdata(currds)
            tf = currds.CurrentFileIndex <= currds.NumObservations;
        end
        
        % Reset datastore
        function reset(currds)
            currds.CurrentFileIndex = 1;
        end
        
        function shufds = shuffle(currds)
            shufds = copy(currds);
            perm = randperm(currds.NumObservations);
            shufds.IDSubset = shufds.IDSubset(perm);
            reset(shufds);
        end
        
        function subds = remove_empty(currds)
            subds = copy(currds);
            
            empty_anns = false(size(currds.IDSubset));
            for id_idx = 1:numel(currds.IDSubset)
                img_id = currds.IDSubset(id_idx);
                
                % Get annotations
                ann_ids = currds.cocoAPI.getAnnIds('imgIds', img_id);
                anns = currds.cocoAPI.loadAnns(ann_ids);
                empty_anns(id_idx) = isempty(anns);
            end
            subds.IDSubset = subds.IDSubset(~empty_anns);
            reset(subds);
        end
        
        function subds = partition(currds, num_partitions, partition_idx)
            subds = copy(currds);
            partition_sizes = diff(fix(linspace(0, currds.NumObservations, num_partitions+1)));
            sum_partition_sizes = [0 cumsum(partition_sizes)];
            startIdx = sum_partition_sizes(partition_idx) + 1;
            endIdx = sum_partition_sizes(partition_idx + 1);
            subds.IDSubset = subds.IDSubset(startIdx:endIdx,:);
            reset(subds);
        end
    end
    
    methods(Access = protected)
        % Maximum number of partitions that can be created
        function n = maxpartitions(obj)
            n = obj.NumObservations;
        end
    end
    
    
end

