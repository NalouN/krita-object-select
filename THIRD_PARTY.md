# Third-party components

The release zip includes these files, unmodified. Exact versions and checksums are in `vendor.json`. The license texts of
the libraries are inside each `.whl` file, and in `object_select/libs/*.dist-info` once installed.

| Component | Used for | License |
|---|---|---|
| [MobileSAM](https://github.com/ChaoningZhang/MobileSAM), based on [Segment Anything](https://github.com/facebookresearch/segment-anything) by Meta | AI model | Apache 2.0 |
| [ONNX version of MobileSAM](https://huggingface.co/Acly/MobileSAM) by Acly | The model files used here | MIT |
| [ONNX Runtime](https://github.com/microsoft/onnxruntime) | Running the model | MIT |
| [OpenCV](https://opencv.org/) ([opencv-python-headless](https://github.com/opencv/opencv-python)) | GrabCut, image processing | Apache 2.0, includes FFmpeg (LGPL 2.1) |
| [NumPy](https://numpy.org/) | Image data | BSD 3-Clause |
