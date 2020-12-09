%% Configure Hardware Environment

% Connect to the Jetson
if ~exist('hwobj', 'var') || ~isa(hwobj, 'jetson')
    hwobj = jetson('192.168.55.1', 'jetson', 'jetson');
end

cfg = coder.gpuConfig('lib');
cfg.Hardware = coder.hardware('NVIDIA Jetson');
cfg.Hardware.BuildDir = '~/matlabObjectRecognition_codegen';
cfg.GenerateExampleMain = 'GenerateCodeAndCompile';
cfg.PostCodeGenCommand = 'setCompileArgs(buildInfo)';
% cfg.DeepLearningConfig = coder.DeepLearningConfig('tensorrt');

%% Generate Code

codegen('-report', '-config ',cfg,'matlabObjectRecognition');


