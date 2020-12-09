function setCompileArgs(buildInfo)
%SETCOMPILEARGS 
compileFlags = {'-Xcompiler -fPIC'};
buildInfo.addCompileFlags(compileFlags);
end

