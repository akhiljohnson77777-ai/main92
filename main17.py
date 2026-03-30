import os
import cv2
import numpy as np
import time

path = input("Enter image path or press Enter to use webcam: ").strip()
use_camera = False
orig = None
if path == "":
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Could not open webcam. Exiting.")
        exit(1)
    use_camera = True
else:
    if not os.path.exists(path):
        print("Image not found. Falling back to webcam.")
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("Could not open webcam. Exiting.")
            exit(1)
        use_camera = True
    else:
        orig = cv2.imread(path)
        if orig is None:
            print("Failed to load image. Exiting.")
            exit(1)

mode = "original"
last_invalid_time = 0
invalid_msg = ""

def apply_tint(frame, tint):
    f = frame.copy()
    if tint == "red":
        f[:, :, 0] = 0
        f[:, :, 1] = 0
    elif tint == "green":
        f[:, :, 0] = 0
        f[:, :, 2] = 0
    elif tint == "blue":
        f[:, :, 1] = 0
        f[:, :, 2] = 0
    return f

def apply_sobel(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    dx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    dy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    mag = np.sqrt(dx * dx + dy * dy)
    maxv = mag.max() if mag.size else 1.0
    if maxv > 0:
        mag = np.uint8(np.clip((mag / maxv) * 255.0, 0, 255))
    else:
        mag = np.uint8(mag)
    edges = cv2.cvtColor(mag, cv2.COLOR_GRAY2BGR)
    return edges

def apply_canny(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 100, 200)
    edges_bgr = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    return edges_bgr

win = "Interactive Filters and Edge Detection - r/g/b : tints | s : Sobel | c : Canny | o : original | q : quit"
cv2.namedWindow(win, cv2.WINDOW_NORMAL)

while True:
    if use_camera:
        ret, frame = cap.read()
        if not ret:
            print("Failed to read from webcam.")
            break
    else:
        frame = orig.copy()

    disp = frame.copy()
    if mode == "red":
        disp = apply_tint(frame, "red")
    elif mode == "green":
        disp = apply_tint(frame, "green")
    elif mode == "blue":
        disp = apply_tint(frame, "blue")
    elif mode == "sobel":
        disp = apply_sobel(frame)
    elif mode == "canny":
        disp = apply_canny(frame)

    info = f"Mode: {mode}  Keys: r/g/b s/c o q"
    cv2.putText(disp, info, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2, cv2.LINE_AA)
    if invalid_msg:
        if time.time() - last_invalid_time < 2.0:
            cv2.putText(disp, invalid_msg, (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2, cv2.LINE_AA)
        else:
            invalid_msg = ""
    cv2.imshow(win, disp)

    key = cv2.waitKey(30) & 0xFF
    if key == ord("q"):
        break
    elif key in (ord("r"), ord("R")):
        mode = "original" if mode == "red" else "red"
    elif key in (ord("g"), ord("G")):
        mode = "original" if mode == "green" else "green"
    elif key in (ord("b"), ord("B")):
        mode = "original" if mode == "blue" else "blue"
    elif key in (ord("s"), ord("S")):
        mode = "sobel"
    elif key in (ord("c"), ord("C")):
        mode = "canny"
    elif key in (ord("o"), ord("O")):
        mode = "original"
    elif key == 255:
        continue
    else:
        if key != 0:
            invalid_msg = f"Unknown key: {key}. Valid keys: r g b s c o q"
            last_invalid_time = time.time()
            print(invalid_msg)

if use_camera:
    cap.release()
cv2.destroyAllWindows()