#include <strings.h>
#include <boost/python.hpp>
#include "rt_nonfinite.h"
#include "matlabObjectRecognition.h"
#include "matlabObjectRecognition_emxAPI.h"
#include "matlabObjectRecognition_terminate.h"

#define IMG_SIZE 224*224*3

boost::python::dict detect(PyObject *imgObj)
{
  // Copy over image input data to a workable format
  Py_buffer view;
  PyObject_GetBuffer(imgObj, &view, PyBUF_SIMPLE);
  
  uint8_T *img = new uint8_T[IMG_SIZE];
  memcpy(img, view.buf, IMG_SIZE);
  PyBuffer_Release(&view);

  boost::python::dict detections_dict;
  static struct0_T detections;
  emxInit_struct0_T(&detections);

  // Run MATLAB generated code
  matlabObjectRecognition(img, &detections);

  char *curr_detections = new char[detections.json->allocatedSize];
  memcpy(curr_detections, detections.json->data, detections.json->allocatedSize);
  memcpy(img, detections.img, IMG_SIZE);

  emxDestroy_struct0_T(detections);

  free(img);
  //detections_dict[std::string("img")] = img;
  detections_dict[std::string("json")] = (const char*) curr_detections;
  
  return detections_dict;
}

BOOST_PYTHON_MODULE(matlabObjectRecognition)
{
  using namespace boost::python;
  def("detect", detect);
}
