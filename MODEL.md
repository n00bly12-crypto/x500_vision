# YOLO11n model

`runtime/yolo11n.onnx` is an ONNX conversion of the [upstream Ultralytics YOLO11n checkpoint](https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n.pt). The model and its upstream implementation are provided by Ultralytics under the [GNU Affero General Public License v3](LICENSE-YOLO11n.txt). Upstream source for the export is available in [Ultralytics v8.3.230](https://github.com/ultralytics/ultralytics/tree/v8.3.230).

Original checkpoint SHA-256

```text
0ebbc80d4a7680d14987a577cd21342b65ecfd94632bd9a8da63ae6417644ee1
```

Published ONNX SHA-256

```text
d15ba02a252b92627dda333b4cff7241aa740971cbc14f34a71890c43c7c367d
```

To reproduce the export with 64-bit Python 3.12, install the conversion dependencies in a separate environment and place the upstream checkpoint in your working folder.

```powershell
python -m pip install ultralytics==8.3.230 torch==2.8.0 torchvision==0.23.0 onnx==1.19.1 numpy==2.2.6 opencv-python==4.12.0.88
python -c "from ultralytics import YOLO; YOLO('yolo11n.pt').export(format='onnx', imgsz=(480,640), batch=1, simplify=False, dynamic=False, opset=17, device='cpu')"
```

Copy the resulting `yolo11n.onnx` into `runtime` to try a fresh export. This extra Python environment is only needed to regenerate the model.
