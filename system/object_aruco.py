"""Single-frame YOLO11n + ArUco preview. Windows capture, optional WSL ROS 2."""
import argparse
import distance
import ast
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import time

import cv2 as cv
import numpy as np
import onnxruntime as ort
from pygrabber.dshow_graph import FilterGraph

from markers import Bridge, MODES, choose, detect, detectors

HERE = Path(__file__).resolve().parent
VERSION = "0.1.0"
W, H = 640, 480
CONFIDENCE, IOU = 0.45, 0.70
cv.setNumThreads(1)


class Objects:
    """The exported detector takes RGB float32 at exactly 640x480, no padding."""
    def __init__(self):
        options = ort.SessionOptions()
        options.intra_op_num_threads = min(4, max(1, (os.cpu_count() or 4) - 1))
        options.inter_op_num_threads = 1
        options.add_session_config_entry("session.intra_op.allow_spinning", "0")
        self.session = ort.InferenceSession(str(HERE/"yolo11n.onnx"), options,
                                            providers=["CPUExecutionProvider"])
        spec = self.session.get_inputs()[0]
        if spec.shape != [1, 3, H, W]:
            raise ValueError(f"Expected [1,3,480,640], got {spec.shape}")
        self.key = spec.name
        self.names = ast.literal_eval(self.session.get_modelmeta().custom_metadata_map["names"])

    def __call__(self, frame):
        blob = cv.dnn.blobFromImage(frame, 1/255., (W,H), swapRB=True)
        raw = self.session.run(None, {self.key:blob})[0][0].T
        scores = raw[:,4:].max(axis=1)
        keep = scores > CONFIDENCE
        if not keep.any():
            return []
        raw, scores = raw[keep], scores[keep]
        ids = raw[:,4:].argmax(axis=1).astype(np.int32)
        xywh = raw[:,:4].copy()
        xywh[:,:2] -= xywh[:,2:]*.5
        selected = cv.dnn.NMSBoxesBatched(xywh.tolist(), scores.tolist(), ids.tolist(),
                                           CONFIDENCE, IOU)
        objects = []
        for j in np.asarray(selected).reshape(-1)[:300]:
            x,y,w,h = map(float,xywh[j])
            cid = int(ids[j])
            box = [max(0.,x), max(0.,y), min(float(W),x+w), min(float(H),y+h)]
            if box[0] < box[2] and box[1] < box[3]:
                objects.append(dict(class_id=cid,label=self.names[cid],score=float(scores[j]),
                                    xyxy_px=[round(v,2) for v in box]))
        return objects


def label(frame, s, x, y, bgr):
    font, size = cv.FONT_HERSHEY_SIMPLEX, .46
    (w,h), _ = cv.getTextSize(s,font,size,1)
    x = max(0, min(W-w-11,x))
    y = max(h+7,min(H-1,y))
    cv.rectangle(frame,(x,y-h-7),(x+w+10,y),bgr,-1)
    cv.putText(frame,s,(x+5,y-4),font,size,(22,25,26),1,cv.LINE_AA)


PANEL = 308
PAGE_SIZE = 6


def preview(frame, packet, fps, mode, state, page=0):
    obj, tag = (255,199,65), (95,240,125)
    out = frame.copy()
    for item in packet["objects"]:
        x,y,u,v = (round(z) for z in item["xyxy_px"])
        cv.rectangle(out,(x,y),(u,v),obj,2,cv.LINE_AA)
        label(out, f"{item['label']} {item['score']:.0%}", x,y,obj)
    estimated = packet.get("range_mode") == "estimated"
    prefix = "~" if estimated else ""
    for m in packet["markers"]:
        pts = np.rint(m["corners_px"]).astype(np.int32)
        x,y = np.rint(m["center_px"]).astype(int)
        cv.polylines(out,[pts],True,tag,2,cv.LINE_AA)
        cv.circle(out,tuple(pts[0]),4,(50,115,255),-1)
        cv.drawMarker(out,(x,y),(0,225,255),cv.MARKER_CROSS,16,2)
        label(out, f"ID {m['id']}  {m['dictionary']}  ({x},{y})",
              int(pts[:,0].min()),int(pts[:,1].min()),tag)
        if "distance_m" in m:
            label(out, f"{prefix}{m['distance_m']:.2f} m", int(pts[:,0].min()),
                  max(42,int(pts[:,1].min())+21),tag)
    dark=(34,29,24)
    out = cv.copyMakeBorder(out,34,29,0,PANEL,cv.BORDER_CONSTANT,value=dark)
    def txt(s,x,y,color=(240,240,240)):
        cv.putText(out,s,(x,y),cv.FONT_HERSHEY_SIMPLEX,.49,color,1,cv.LINE_AA)
    txt(packet["camera"].upper()+"  640x480",10,23)
    txt(f"Objects  {len(packet['objects'])}",215,23,obj)
    txt(f"ArUco  {len(packet['markers'])}",353,23,tag)
    txt(f"{fps:.1f} FPS",528,23)
    txt("ROS 2: "+state,10,534)
    if packet.get("marker_profile") == "field":
        txt(packet["range_status"],205,534,tag)
    else:
        txt("D: "+mode,220,534)
    txt("Q / Esc: quit",508,534)
    if "range_status" in packet and packet["marker_profile"] != "field":
        txt(packet["range_status"],350,534,tag)
    # Draw outside the source frame. Measurements always refer to 640 x 480.
    muted = (186,176,164)
    left = W+14
    cv.rectangle(out,(W,0),(W+PANEL-1,H+62),(40,34,28),-1)
    tags = sorted(packet["markers"],key=lambda m:(m["id"],m["dictionary"]))
    pages = max(1,(len(tags)+PAGE_SIZE-1)//PAGE_SIZE)
    start = page % pages * PAGE_SIZE
    txt(f"ArUco  {len(tags)}",left,24,tag)
    txt(packet.get("range_mode","test").upper(),left+134,24,(60,200,255) if estimated else tag)
    txt("X right   Y down   Z forward  (m)",left,48,muted)
    if not tags:
        txt("No marker in view",left,89)
    for i,m in enumerate(tags[start:start+PAGE_SIZE]):
        y = 83+76*i
        cv.line(out,(left,y-22),(W+PANEL-14,y-22),(72,64,54))
        txt(f"ID {m['id']}   {m['dictionary']}",left,y)
        valid = "distance_m" in m
        txt(f"{prefix}{m['distance_m']:.2f} m" if valid else "-- m",left+200,y,tag)
        x,y_px = m["center_px"]
        if valid:
            dx,dy,dz = m["xyz_m"]
            txt(f"X {dx:+.2f}   Y {dy:+.2f}   Z {dz:.2f}",left,y+22,tag)
        else:
            txt("Range unavailable",left,y+22,muted)
        detail = f"({x:.0f}, {y_px:.0f}) px"
        if valid and "reference_m" in packet and m["id"]==packet["reference_id"] and m["dictionary"]=="4X4_50":
            detail += f"   err {(m['distance_m']-packet['reference_m'])*100:+.1f} cm"
        txt(detail,left,y+43,muted)
    txt(f"M: recalibrate   N: page {page%pages+1}/{pages}" if pages>1 else ("65 deg assumed   M: calibrate" if estimated else "M: recalibrate"),left,534,muted)
    return out


def normalize(frame):
    if frame.shape[:2] != (H,W):
        # Some webcams ignore requested modes. Preserve shape and pixel alignment.
        h,w = frame.shape[:2]
        scale = min(W/w, H/h)
        u,v = round(w*scale), round(h*scale)
        resized = cv.resize(frame,(u,v),interpolation=cv.INTER_AREA)
        frame = np.zeros((H,W,3), np.uint8)
        x,y = (W-u)//2,(H-v)//2
        frame[y:y+v,x:x+u] = resized
    return frame


def process(frame, role, stamp, engines, model, pool):
    frame = normalize(frame)
    inference = pool.submit(model,frame)
    markers = detect(frame,engines)
    packet = dict(camera=role,read_time_ns=stamp,width=W,height=H,
                  markers=markers, objects=inference.result())
    return frame,packet


def apply_profile(pkt, method, params, field=False):
    pkt["marker_profile"] = "field" if field else "practice"
    pkt["range_mode"] = method
    if method == "estimated":
        pkt["assumed_hfov_deg"] = 65
    if field:
        pkt["range_status"] = "FIELD 1-4: 500 mm | 5-6: 700 mm"
    else:
        prefix = "+/- " if method == "estimated" else ""
        pkt["range_status"] = f"{prefix}{params[2]*1000:g} mm"
    for marker in pkt["markers"]:
        distance.measure(marker, params, field)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", action="version", version="X500 Vision v" + VERSION)
    ap.add_argument("--field", action="store_true", help="Use the stacked X500 Live field (4X4_50 IDs 1 to 6)")
    ap.add_argument("--marker-id", type=int, help="Reference ID for --verify (default 7 in practice, 1 in field)")
    ap.add_argument("role",choices=["laptop","external"])
    ap.add_argument("--probe",action="store_true",help="Read and process 12 frames, without saving or publishing")
    ap.add_argument("--check",action="store_true",help="Run both detectors on the generated marker")
    ap.add_argument("--calibrate", action="store_true")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    if args.marker_id is not None and not args.verify:
        ap.error("--marker-id requires --verify")
    ref_id = args.marker_id if args.marker_id is not None else (1 if args.field else 7)
    if ref_id not in (distance.FIELD_SIDES if args.field else (7,)):
        ap.error("Use ID 1 to 6 in field mode or 7 in practice")
    if args.verify:
        reference = distance.positive(f"Camera optical center to marker {ref_id} center in meters: ")
        print(f"Show 4X4_50 ID {ref_id}. Error = displayed range minus reference.")

    page = 0
    mode = 0
    modes = ["4X4_50"] if args.field else MODES
    engines = detectors(modes[mode])
    model = Objects()
    if args.check:
        family = cv.aruco.getPredefinedDictionary(cv.aruco.DICT_4X4_50)
        tile = cv.aruco.generateImageMarker(family, ref_id, 240)
        marker = np.full((H, W, 3), 255, np.uint8)
        marker[120:360, 200:440] = cv.cvtColor(tile, cv.COLOR_GRAY2BGR)
        with ThreadPoolExecutor(1) as pool:
            frame,pkt = process(marker,args.role,time.time_ns(),engines,model,pool)
        assert [m["id"] for m in pkt["markers"]] == [ref_id]
        preview(frame,pkt,0,modes[mode],"test")
        print(f"PASS: YOLO11n and test marker ID {ref_id}")
        return
    names = FilterGraph().get_input_devices()
    index = choose(args.role,names)
    print(f"Selected {args.role}: {names[index]} (DirectShow {index})")
    title = "Object + ArUco  |  "+args.role.upper()
    cap = cv.VideoCapture(index,cv.CAP_DSHOW)
    bridge = None
    try:
        if not cap.isOpened():
            raise RuntimeError("Cannot open camera. Close other camera apps and check Windows permissions.")
        cap.set(cv.CAP_PROP_FRAME_WIDTH,W)
        cap.set(cv.CAP_PROP_FRAME_HEIGHT,H)
        n = misses = 0
        fps = 0.
        with ThreadPoolExecutor(1) as pool:
            while True:
                ok, frame = cap.read()
                stamp = time.time_ns()
                if not ok or frame is None or frame.size==0:
                    misses += 1
                    if misses>15:
                        raise RuntimeError("No frames. Reconnect the selected camera and restart.")
                    time.sleep(.05)
                    continue
                if n == 0:
                    print(f"Capture {frame.shape[1]}x{frame.shape[0]}; processing 640x480")
                    shape = frame.shape
                    path = distance.profile(args.role,names[index],shape)
                    method, params = distance.live_profile(path,shape,args.field)
                    if args.calibrate:
                        params = distance.setup(cap,path,frame,normalize)
                        method = "calibrated"
                        if params is None:
                            return
                        # Discard the frame grabbed before interactive setup.
                        ok, frame = cap.read()
                        stamp = time.time_ns()
                        if not ok or frame is None:
                            raise RuntimeError("Reconnect camera and restart.")
                if frame.shape != shape:
                    raise RuntimeError("Capture resolution changed. Restart the launcher.")
                misses=0
                frame,pkt = process(frame,args.role,stamp,engines,model,pool)
                apply_profile(pkt, method, params, args.field)
                if n == 0:
                    print(method.upper(), pkt["marker_profile"], pkt["range_status"])
                if args.verify:
                    pkt["reference_m"] = reference
                    pkt["reference_id"] = ref_id
                now=time.perf_counter()
                n+=1
                if n==1:
                    start=last=now
                else:
                    instant=1/max(.001,now-last)
                    fps=instant if n==2 else .85*fps+.15*instant
                    last=now
                if args.probe:
                    preview(frame,pkt,fps,modes[mode],"test")
                    if n>=12:
                        print(f"PASS: both detectors on {n} frames; {(n-1)/(now-start):.1f} FPS after first frame")
                        break
                    continue
                if bridge is None:
                    cv.namedWindow(title,cv.WINDOW_NORMAL | cv.WINDOW_KEEPRATIO)
                    cv.resizeWindow(title,W+PANEL,H+63)
                    bridge=Bridge()
                bridge.submit(pkt)
                cv.imshow(title,preview(frame,pkt,fps,modes[mode],bridge.state,page))
                key=cv.waitKey(1)&255
                if key in (27,81,113) or cv.getWindowProperty(title,cv.WND_PROP_VISIBLE)<1:
                    break
                if not args.field and method == "estimated" and key in (43,61,45,95):
                    params = distance.adjust_width(path,params,1 if key in (43,61) else -1)
                if key in (77,109):
                    cv.destroyWindow(title)
                    ok, fresh = cap.read()
                    if not ok or fresh is None or fresh.shape != shape:
                        raise RuntimeError("Camera stream changed. Restart the launcher.")
                    updated = distance.setup(cap,path,fresh,normalize)
                    if updated is not None:
                        method, params = "calibrated", updated
                    cv.namedWindow(title,cv.WINDOW_NORMAL | cv.WINDOW_KEEPRATIO)
                    cv.resizeWindow(title,W+PANEL,H+63)
                    last = time.perf_counter()
                if key in (78,110):
                    page += 1
                if not args.field and key in (68,100):
                    mode=(mode+1)%len(modes)
                    engines=detectors(modes[mode])
    finally:
        cap.release()
        cv.destroyAllWindows()
        if bridge:
            bridge.close()


if __name__=="__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (RuntimeError,ValueError,cv.error,OSError) as e:
        sys.exit(str(e))
