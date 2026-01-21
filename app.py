import cv2
import numpy as np
from ultralytics import YOLO
from dearpygui import dearpygui as dpg

# ==============================
# YOLO MODEL
# ==============================
model = YOLO("yolov8m.pt")

# ==============================
# CUSTOM DESCRIPTIONS
# ==============================
CUSTOM_INFO = {
    "person": {
        "tool": "Person Detection Tool",
        "description": "Detects a human presence in the image.",
        "usage": "Capture an image containing a person."
    },
    "car": {
        "tool": "Vehicle Detection Tool",
        "description": "Detects cars and road vehicles.",
        "usage": "Capture an image of a vehicle."
    },
    "tv": {
        "tool": "TV Detection Tool",
        "description": "Recognizes televisions and display screens.",
        "usage": "Capture an image of a TV or monitor."
    }
}

def generate_object_info(class_name):
    return {
        "tool": f"{class_name.title()} Detection Tool",
        "description": f"Detects an object classified as '{class_name}'.",
        "usage": f"Capture an image containing a {class_name}."
    }

def get_object_info(class_name):
    return CUSTOM_INFO.get(class_name, generate_object_info(class_name))

# ==============================
# CAMERA
# ==============================
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

FRAME_W, FRAME_H = 360, 480
last_frame = np.zeros((FRAME_H, FRAME_W, 4), dtype=np.float32)

# ==============================
# DEAR PYGUI SETUP
# ==============================
dpg.create_context()

with dpg.texture_registry():
    dpg.add_raw_texture(
        FRAME_W,
        FRAME_H,
        last_frame,
        format=dpg.mvFormat_Float_rgba,
        tag="camera_texture"
    )

def capture_image():
    ret, frame = cap.read()
    if not ret:
        return

    results = model(frame, conf=0.4, verbose=False)
    detected_class = None

    for box in results[0].boxes:
        cls_name = model.names[int(box.cls[0])]
        detected_class = cls_name

        x1, y1, x2, y2 = map(int, box.xyxy[0])
        conf = float(box.conf[0])

        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(
            frame,
            f"{cls_name} {conf:.2f}",
            (x1, y1 - 6),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )
        break  # single object (Lens-style)

    if detected_class:
        info = get_object_info(detected_class)
        dpg.set_value("tool_text", f"🔍 {info['tool']}")
        dpg.set_value("desc_text", f"Description: {info['description']}")
        dpg.set_value("usage_text", f"How to use: {info['usage']}")
    else:
        dpg.set_value("tool_text", "🔍 Tool Name —")
        dpg.set_value("desc_text", "Description: No object detected.")
        dpg.set_value("usage_text", "How to use: Try better lighting or angle.")

    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGBA)
    frame = cv2.resize(frame, (FRAME_W, FRAME_H))
    frame = frame.astype(np.float32) / 255.0

    dpg.set_value("camera_texture", frame)

# ==============================
# UI LAYOUT
# ==============================
with dpg.window(label="YOLOv8 Lens", width=400, height=860):
    dpg.add_image("camera_texture")

    dpg.add_spacing(count=2)
    dpg.add_button(label="📸 Capture", height=40, callback=capture_image)
    dpg.add_spacing(count=2)

    with dpg.child_window(height=260):
        dpg.add_text("🔍 Tool Name —", tag="tool_text")
        dpg.add_spacing(count=1)
        dpg.add_text("Description —", wrap=360, tag="desc_text")
        dpg.add_spacing(count=1)
        dpg.add_text("How to use —", wrap=360, tag="usage_text")

# ==============================
# RUN
# ==============================
dpg.create_viewport(title="YOLOv8 Lens (Capture Mode)", width=400, height=860)
dpg.setup_dearpygui()
dpg.show_viewport()
dpg.start_dearpygui()

cap.release()
dpg.destroy_context()
