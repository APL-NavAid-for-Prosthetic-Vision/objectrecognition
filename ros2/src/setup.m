function setup(root_path)

if ~isdeployed
    if nargin < 1 || isempty(root_path)
        root_path = mfilename('fullpath');
        [root_path, ~, ~] = fileparts(root_path);
    end
    
    addpath(root_path);
    % Add COCO API
    addpath(fullfile(root_path, 'cocoapi', 'MatlabAPI'));
end