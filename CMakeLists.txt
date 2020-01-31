cmake_minimum_required(VERSION 3.12)
project(objectrecognition LANGUAGES CUDA CXX)

# Default to C99
if(NOT CMAKE_C_STANDARD)
  set(CMAKE_C_STANDARD 99)
endif()

# Default to C++14
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Xcompiler=-Wall,-Wextra)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)
find_package(python_cmake_module REQUIRED)
find_package(PythonExtra MODULE REQUIRED)
find_package(PythonInterp REQUIRED)
find_package(SDL REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)

if (PYTHONINTERP_FOUND)
  if (UNIX AND NOT APPLE)
    if (PYTHON_VERSION_MAJOR EQUAL 3)
        find_package(Boost COMPONENTS python${PYTHON_VERSION_SUFFIX})
        find_package(PythonInterp 3)
        find_package(PythonLibs 3 REQUIRED)
    else()
        find_package(Boost COMPONENTS python)
        find_package(PythonInterp)
        find_package(PythonLibs REQUIRED)
    endif()
  else()	
    if (PYTHON_VERSION_MAJOR EQUAL 3)
        find_package(Boost COMPONENTS python${PYTHON_VERSION_MAJOR}${PYTHON_VERSION_MINOR})
        find_package(PythonInterp 3)
        find_package(PythonLibs 3 REQUIRED)
    else()
        find_package(Boost COMPONENTS python${PYTHON_VERSION_MAJOR}${PYTHON_VERSION_MINOR})
        find_package(PythonInterp)
        find_package(PythonLibs REQUIRED)
    endif()
  endif()
else()
    message("Python not found")
endif()

message(STATUS "PYTHON_LIBRARIES = ${PYTHON_LIBRARIES}")
message(STATUS "PYTHON_EXECUTABLE = ${PYTHON_EXECUTABLE}")
message(STATUS "PYTHON_INCLUDE_DIRS = ${PYTHON_INCLUDE_DIRS}")
message(STATUS "Boost_LIBRARIES = ${Boost_LIBRARIES}")

set(matlabObjectRecognition_LIBRARIES ${CMAKE_CURRENT_SOURCE_DIR}/src/codegen/lib/matlabObjectRecognition/matlabObjectRecognition.a ${Boost_LIBRARIES} ${PYTHON_LIBRARIES} ${SDL_LIBRARY} -lcudnn -lcublas)
INCLUDE_DIRECTORIES(${Boost_INCLUDE_DIRS} ${PYTHON_INCLUDE_DIRS} ${CMAKE_CUDA_TOOLKIT_INCLUDE_DIRECTORIES} ${SDL_INCLUDE_DIRECTORIES} ${CMAKE_CURRENT_SOURCE_DIR}/src/codegen/lib/matlabObjectRecognition)

set(CMAKE_CUDA_HOST_LINK_LAUNCHER "nvcc")
set(CMAKE_SHARED_LIBRARY_CUDA_FLAGS "-Xcompiler -fPIC")

# Print all variables
#get_cmake_property(_variableNames VARIABLES)
#list (SORT _variableNames)
#foreach (_variableName ${_variableNames})
#    message(STATUS "${_variableName}=${${_variableName}}")
#endforeach()

# Install python files
ament_python_install_package(${PROJECT_NAME})

# Create MATLAB module
PYTHON_ADD_MODULE(matlabObjectRecognition src/matlabObjectRecognition.cu)
TARGET_LINK_LIBRARIES(matlabObjectRecognition ${matlabObjectRecognition_LIBRARIES})
#FILE(COPY matlabObjectRecognition.py DESTINATION .)

#target_include_directories(objectrecognition PUBLIC
#  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
#  $<INSTALL_INTERFACE:include>)

install(TARGETS matlabObjectRecognition
  EXPORT export_${PROJECT_NAME}
  DESTINATION lib/${PROJECT_NAME}
)
  
file(GLOB ${PROJECT_NAME}_PY
  "${PROJECT_NAME}/*.py"
)
  
install(PROGRAMS ${${PROJECT_NAME}_PY}
  DESTINATION lib/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # the following line skips the linter which checks for copyrights
  # uncomment the line when a copyright and license is not present in all source files
  #set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # uncomment the line when this package is not in a git repo
  #set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()