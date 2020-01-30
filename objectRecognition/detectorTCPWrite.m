function detectorTCPWrite(socket, detections)
%DETECTORTCPWRITE Write detections to ROS2 node via TCP

% Convert to bytes
detections = uint8(detections);

% Write the number of bytes we're going to transmit first
write(socket, uint8(['<' num2str(numel(detections)) '>']));

% Write the bytes
write(socket, detections);

end

