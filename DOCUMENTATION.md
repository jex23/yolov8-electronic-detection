# Tool Identifier System — Documentation

**Project:** Tool Identifier System
**Model:** YOLO11 (Ultralytics)
**Language:** Python 3
**UI Framework:** Tkinter
**Last Updated:** 2026-02-24

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Requirements and Dependencies](#2-requirements-and-dependencies)
3. [File Structure](#3-file-structure)
4. [How the Code Works](#4-how-the-code-works)
   - 4.1 Imports
   - 4.2 YOLO Model Loading
   - 4.3 CUSTOM_INFO Dictionary
   - 4.4 get_object_info Function
   - 4.5 UI Constants and Colors
   - 4.6 Tkinter Window Layout
   - 4.7 Camera Feed Logic
   - 4.8 scan_tool Function
   - 4.9 update_camera Loop
5. [Supported Tools](#5-supported-tools)
6. [How to Run](#6-how-to-run)
7. [How to Add New Classes](#7-how-to-add-new-classes)
8. [Troubleshooting](#8-troubleshooting)

---

## 1. Project Overview

The **Tool Identifier System** is a real-time object detection application designed to identify electronics components and tools using a webcam. When the user presses the **SCAN TOOL** button, the system captures the current camera frame, runs it through a YOLO11 detection model, and displays structured information about the detected object on the screen.

The application targets the following electronics components:

- Arduino, Oscilloscope, Sensor, IC, Resistor, Breadboard
- Raspberry Pi, LED, Analog Tester, Transistor
- Transformer, Inductor, Jumper Wire, PCB

Each detected component shows its **Tool Name**, **Function**, **Description**, and **How to Use** in dedicated labeled panels inside the UI.

---

## 2. Requirements and Dependencies

| Package          | Purpose                                      |
|------------------|----------------------------------------------|
| `ultralytics`    | Loads and runs the YOLO11 detection model    |
| `opencv-python`  | Captures webcam frames and draws bounding boxes |
| `Pillow (PIL)`   | Converts OpenCV frames for Tkinter display   |
| `numpy`          | Array operations for image processing        |
| `tkinter`        | Built-in Python GUI framework (no install needed) |

Install all dependencies with:

```
pip install ultralytics opencv-python pillow numpy
```

---

## 3. File Structure

```
yolov8/
├── app.py              ← Main application (all logic + UI)
├── yolo11m.pt          ← YOLO11 model weights file
├── requirements.txt    ← Python package list
└── DOCUMENTATION.md    ← This documentation file
```

---

## 4. How the Code Works

### 4.1 Imports

```python
import cv2
import numpy as np
import tkinter as tk
from PIL import Image, ImageTk
from ultralytics import YOLO
```

- **cv2** — OpenCV handles all camera capture and image drawing (bounding boxes, labels).
- **numpy** — Used internally by OpenCV for image array operations.
- **tkinter** — Python's built-in GUI library builds the application window and all widgets.
- **PIL / ImageTk** — Bridges OpenCV BGR images and Tkinter-compatible PhotoImage objects for live camera display.
- **YOLO** — Ultralytics interface that loads the YOLO11 model and runs inference.

---

### 4.2 YOLO Model Loading

```python
model = YOLO("yolo11m.pt")
```

This line loads the YOLO11 medium model weights from the local file `yolo11m.pt`. If the file is not found, Ultralytics automatically downloads it from the internet on first run.

The model is loaded **once at startup** (not per detection) to avoid repeated overhead. For a **custom-trained model** fine-tuned on electronics components, replace `"yolo11m.pt"` with the path to your own `.pt` weights file.

---

### 4.3 CUSTOM_INFO Dictionary

```python
CUSTOM_INFO = {
    "arduino": {
        "name": "Arduino",
        "function": "...",
        "description": "...",
        "usage": "..."
    },
    ...
}
```

This dictionary stores structured information for each supported electronics class. The **key** is the lowercase class name exactly as the model will output it (e.g., `"arduino"`, `"pcb"`, `"jumper wire"`). Each entry has four fields:

| Field         | Displayed As  | Content                                      |
|---------------|---------------|----------------------------------------------|
| `name`        | Tool Name     | Display name shown in the Tool Name field    |
| `function`    | FUNCTION      | Short one-line role of the component         |
| `description` | DESCRIPTION   | Technical detail about the component         |
| `usage`       | HOW TO USE    | Instructions for capturing it with the camera |

The dictionary contains **14 entries** covering all supported electronics tools.

---

### 4.4 get_object_info Function

```python
def get_object_info(class_name):
    key = class_name.lower()
    if key in CUSTOM_INFO:
        return CUSTOM_INFO[key]
    return {
        "name": class_name.title(),
        "function": f"Identifies '{class_name}' objects in the camera view.",
        "description": f"An object classified as '{class_name}' by the detection model.",
        "usage": f"Capture a clear image containing a {class_name} and press SCAN TOOL."
    }
```

This function accepts a class name string (as returned by the YOLO model) and returns the matching info dictionary. It converts the name to lowercase for a case-insensitive lookup. If the detected class is not in `CUSTOM_INFO`, a **generic fallback** entry is generated automatically — so the app handles any class the model detects, not just the 14 predefined ones.

---

### 4.5 UI Constants and Colors

```python
WINDOW_W   = 380
CAMERA_W   = 340
CAMERA_H   = 210
BG         = "#f0f0f0"   # Light gray background
HEADER_BG  = "#0d2157"   # Dark navy header
HEADER_FG  = "#ffffff"   # White text
FIELD_BG   = "#e4e4e4"   # Gray input fields
BTN_BG     = "#1565c0"   # Blue button
BTN_HOVER  = "#1976d2"   # Lighter blue on hover
BTN_FG     = "#ffffff"   # White button text
LABEL_FG   = "#333333"   # Dark gray labels
SMALL_FG   = "#777777"   # Light gray subtitle
BORDER_CLR = "#bbbbbb"   # Field border color
```

All visual constants are declared in one place for easy customization. The color scheme follows a **dark navy + light gray + blue button** design matching the target UI layout.

---

### 4.6 Tkinter Window Layout

The UI is built top-to-bottom using Tkinter's `pack` geometry manager:

```
┌──────────────────────────────────────┐
│       TOOL IDENTIFIER SYSTEM         │  ← Dark navy header (Label)
├──────────────────────────────────────┤  ← Blue accent line (Frame, h=3)
│                                      │
│          [ Camera Feed ]             │  ← cam_label inside cam_outer Frame
│                                      │
│  Detected Tool: Arduino              │  ← detected_label (updates on scan)
├──────────────────────────────────────┤
│  Tool Name:   [________________]     │  ← Entry widget (readonly)
│  FUNCTION:    [________________]     │  ← Text widget (height=2, disabled)
│  DESCRIPTION: [________________]     │  ← Text widget (height=3, disabled)
│  HOW TO USE:  [________________]     │  ← Text widget (height=2, disabled)
├──────────────────────────────────────┤
│            [ SCAN TOOL ]             │  ← Button (blue, full-width)
├──────────────────────────────────────┤
│  Supported Tools                     │
│  Arduino, Oscilloscope, Sensor...    │  ← Wrapped label listing all classes
└──────────────────────────────────────┘
```

**Helper functions used:**

- `make_label(parent, text)` — Creates a bold gray section label.
- `make_text(parent, height)` — Creates a bordered readonly multi-line Text widget inside a border Frame.
- `make_entry_field(parent)` — Creates a readonly single-line Entry and returns its `StringVar`.

All info fields are set to `state="disabled"` by default so users cannot type into them. They are temporarily enabled (`state="normal"`) only during the `set_text()` update and then disabled again.

---

### 4.7 Camera Feed Logic

```python
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
```

Opens the default webcam (index `0`) using Windows DirectShow (`CAP_DSHOW`) for low-latency capture on Windows.

```python
def show_frame(frame):
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(rgb)
    img = img.resize((CAMERA_W, CAMERA_H), Image.LANCZOS)
    imgtk = ImageTk.PhotoImage(image=img)
    cam_label.imgtk = imgtk
    cam_label.config(image=imgtk, width=CAMERA_W, height=CAMERA_H)
```

OpenCV reads frames in **BGR** color order. This function:
1. Converts BGR → RGB (required by Pillow).
2. Resizes the frame to the fixed camera display area (340×210 px).
3. Converts to a Tkinter-compatible `PhotoImage`.
4. Assigns it to `cam_label.imgtk` — this reference **must be kept** to prevent Python garbage collection from deleting the image before Tkinter renders it.

```python
def update_camera():
    global current_frame
    ret, frame = cap.read()
    if ret:
        current_frame = frame
        show_frame(frame)
    root.after(30, update_camera)
```

`update_camera` runs in a non-blocking loop using `root.after(30, ...)`, which schedules the function to be called again 30 ms later (~33 FPS). This keeps the camera feed live without freezing the Tkinter event loop. Each frame is also stored in `current_frame` for use when the user presses SCAN TOOL.

---

### 4.8 scan_tool Function

```python
def scan_tool():
    global current_frame
    if current_frame is None:
        return

    frame = current_frame.copy()
    results = model(frame, conf=0.4, verbose=False)
    detected_class = None

    for box in results[0].boxes:
        cls_name = model.names[int(box.cls[0])]
        detected_class = cls_name
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        conf = float(box.conf[0])
        cv2.rectangle(frame, (x1, y1), (x2, y2), (30, 160, 60), 2)
        cv2.putText(frame, f"{cls_name} {conf:.2f}", ...)
        break

    show_frame(frame)
    ...
```

This is the core detection function, triggered when the user presses **SCAN TOOL**:

1. **Copies** `current_frame` so the original is not modified.
2. **Runs YOLO11 inference** with a confidence threshold of `conf=0.4` (40%). Objects detected below this confidence are ignored. `verbose=False` suppresses console output.
3. **Iterates over detected boxes** — only the **first** box is processed (`break` after first), keeping the display clean and focused on the primary object.
4. Extracts `cls_name` from `model.names` using the class index, and bounding box coordinates from `box.xyxy[0]`.
5. **Draws a green rectangle** and confidence label on the frame using OpenCV.
6. Calls `show_frame(frame)` to update the camera display with the annotated image.
7. Looks up the class in `CUSTOM_INFO` via `get_object_info()` and updates all four UI text fields:
   - `tool_name_var.set(...)` — updates the Tool Name Entry.
   - `set_text(widget, text)` — enables, clears, inserts, then disables each Text widget.
8. If no object is detected, fields are cleared and a "No object detected" message is shown.

---

### 4.9 update_camera Loop

```python
update_camera()
root.mainloop()

cap.release()
```

- `update_camera()` is called once to start the continuous camera loop.
- `root.mainloop()` starts the Tkinter event loop, keeping the window open and responsive.
- After the window is closed, `cap.release()` properly releases the webcam resource.

---

## 5. Supported Tools

| # | Class Key       | Display Name              |
|---|-----------------|---------------------------|
| 1 | `arduino`       | Arduino                   |
| 2 | `oscilloscope`  | Oscilloscope              |
| 3 | `sensor`        | Sensor                    |
| 4 | `ic`            | IC (Integrated Circuit)   |
| 5 | `resistor`      | Resistor                  |
| 6 | `breadboard`    | Breadboard                |
| 7 | `raspberry pi`  | Raspberry Pi              |
| 8 | `led`           | LED (Light Emitting Diode)|
| 9 | `analog tester` | Analog Tester             |
|10 | `transistor`    | Transistor                |
|11 | `transformer`   | Transformer               |
|12 | `inductor`      | Inductor                  |
|13 | `jumper wire`   | Jumper Wire               |
|14 | `pcb`           | PCB (Printed Circuit Board)|

> **Note:** The class keys must exactly match the class names returned by your YOLO model. The default `yolo11m.pt` is trained on COCO (80 common objects) and will NOT detect these electronics classes. You need a **custom-trained YOLO11 model** fine-tuned on electronics components for detection to work correctly.

---

## 6. How to Run

### Step 1 — Install dependencies

```
pip install ultralytics opencv-python pillow numpy
```

### Step 2 — Place the model file

Put your YOLO11 model file (`yolo11m.pt` or your custom `.pt` file) in the same folder as `app.py`.

### Step 3 — Connect your webcam

Make sure a webcam is connected and accessible at index `0`.

### Step 4 — Run the app

```
python app.py
```

### Step 5 — Scan a tool

1. Hold the electronics component in front of the camera.
2. Ensure good lighting.
3. Press the **SCAN TOOL** button.
4. Read the Tool Name, Function, Description, and How to Use in the panels.

---

## 7. How to Add New Classes

To add support for a new electronics component:

1. Open `app.py`.
2. Add a new entry to the `CUSTOM_INFO` dictionary:

```python
"component_name": {
    "name": "Display Name",
    "function": "Short one-line function description.",
    "description": "Detailed technical description of the component.",
    "usage": "How to hold it in front of the camera for best detection."
},
```

3. Make sure `"component_name"` exactly matches the class name your YOLO model outputs (lowercase).
4. The Supported Tools panel at the bottom will automatically include the new class on next run.

---

## 8. Troubleshooting

| Problem                          | Cause                              | Solution                                              |
|----------------------------------|------------------------------------|-------------------------------------------------------|
| Black camera feed                | Webcam not found at index 0        | Try `cv2.VideoCapture(1)` or check device manager     |
| No object detected               | Wrong model or low confidence      | Use a custom-trained model; try `conf=0.3`            |
| Wrong class name displayed       | Class key mismatch in CUSTOM_INFO  | Print `model.names` and match keys exactly            |
| App freezes on startup           | Model download in progress         | Wait for `yolo11m.pt` to finish downloading           |
| `ModuleNotFoundError`            | Missing package                    | Run `pip install ultralytics opencv-python pillow`    |

---

*End of Documentation*
