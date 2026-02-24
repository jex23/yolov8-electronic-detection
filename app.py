import cv2
import numpy as np
import tkinter as tk
from PIL import Image, ImageTk
from ultralytics import YOLO

# ==============================
# YOLO MODEL
# ==============================
model = YOLO("yolo11m.pt")

# ==============================
# CUSTOM DESCRIPTIONS
# ==============================
CUSTOM_INFO = {
    "arduino": {
        "name": "Arduino",
        "function": "Microcontroller board that reads sensor inputs and controls outputs like LEDs and motors.",
        "description": "An open-source electronics platform with digital/analog I/O pins, programmable via USB using the Arduino IDE. Widely used in robotics, automation, and IoT projects.",
        "usage": "Point the camera at an Arduino board (Uno, Nano, Mega, etc.) and press SCAN TOOL."
    },
    "oscilloscope": {
        "name": "Oscilloscope",
        "function": "Measures and displays electrical signal waveforms over time.",
        "description": "A test instrument that visualizes voltage changes over time, showing waveform shape, frequency, amplitude, and phase. Essential for electronics debugging and signal analysis.",
        "usage": "Capture the oscilloscope front panel or display screen and press SCAN TOOL."
    },
    "sensor": {
        "name": "Sensor",
        "function": "Converts a physical quantity into an electrical signal for processing.",
        "description": "Electronic sensors detect environmental changes such as temperature, light, motion, humidity, and pressure. Widely used in embedded systems, robotics, and IoT applications.",
        "usage": "Capture the sensor module with body and pins visible, then press SCAN TOOL."
    },
    "ic": {
        "name": "IC (Integrated Circuit)",
        "function": "Performs logic operations, signal processing, amplification, or voltage regulation.",
        "description": "A miniaturized electronic circuit on a semiconductor chip containing transistors, resistors, and capacitors. ICs are the fundamental building blocks of all modern electronic devices.",
        "usage": "Capture the IC chip with its markings clearly visible and press SCAN TOOL."
    },
    "resistor": {
        "name": "Resistor",
        "function": "Limits and controls the flow of electric current in a circuit.",
        "description": "A passive two-terminal component that opposes current flow. Identified by color-coded bands indicating resistance value in ohms (Ω) and tolerance percentage.",
        "usage": "Place the resistor flat with color bands clearly visible and press SCAN TOOL."
    },
    "breadboard": {
        "name": "Breadboard",
        "function": "Provides a solderless platform for prototyping and testing electronic circuits.",
        "description": "A reusable prototyping board with rows of interconnected holes for inserting component leads and wires. Power rails run along the sides for easy voltage distribution.",
        "usage": "Capture the breadboard surface (populated or empty) and press SCAN TOOL."
    },
    "raspberry pi": {
        "name": "Raspberry Pi",
        "function": "Single-board computer used for programming, IoT projects, and hardware interfacing.",
        "description": "A credit-card-sized computer running a full Linux OS. Features GPIO pins for hardware control and supports Python, C, and more. Used in IoT, robotics, and media systems.",
        "usage": "Capture the Raspberry Pi board showing the GPIO header and press SCAN TOOL."
    },
    "led": {
        "name": "LED (Light Emitting Diode)",
        "function": "Emits light when current flows through it; used as indicators and light sources.",
        "description": "A semiconductor diode that produces light when forward-biased. Available in various colors. Has polarity: the longer leg is the anode (+) and the shorter leg is the cathode (-).",
        "usage": "Capture the LED showing both legs clearly and press SCAN TOOL."
    },
    "analog tester": {
        "name": "Analog Tester",
        "function": "Measures voltage, current, and resistance using a needle deflection display.",
        "description": "A measuring instrument using a moving-coil meter to display readings via a needle on a printed scale. Used to test continuity, AC/DC voltage, and resistance in circuits.",
        "usage": "Capture the front face showing the scale and pointer clearly, then press SCAN TOOL."
    },
    "transistor": {
        "name": "Transistor",
        "function": "Amplifies or switches electronic signals and electrical power.",
        "description": "A three-terminal semiconductor device with Base (B), Collector (C), and Emitter (E). Available as BJT (current-controlled) and MOSFET (voltage-controlled) types.",
        "usage": "Capture the transistor with three legs and body marking visible, then press SCAN TOOL."
    },
    "transformer": {
        "name": "Transformer",
        "function": "Transfers electrical energy between circuits and steps voltage up or down.",
        "description": "An electromagnetic device using inductive coupling between coils to transfer energy. Step-up transformers increase voltage; step-down transformers decrease it. Used in power supplies.",
        "usage": "Capture the transformer core and winding or its enclosure and press SCAN TOOL."
    },
    "inductor": {
        "name": "Inductor",
        "function": "Stores energy in a magnetic field and opposes changes in current flow.",
        "description": "A passive coil-based component that stores electromagnetic energy. Used in filters, oscillators, and switching power supplies. Inductance is measured in Henrys (H).",
        "usage": "Capture the inductor coil or ferrite/toroidal core clearly and press SCAN TOOL."
    },
    "jumper wire": {
        "name": "Jumper Wire",
        "function": "Connects components and modules on a breadboard or development board.",
        "description": "Short insulated wires with connector pins used for prototyping. Available in male-to-male, male-to-female, and female-to-female configurations in various colors.",
        "usage": "Capture the jumper wire bundle or individual wire with connectors visible, then press SCAN TOOL."
    },
    "pcb": {
        "name": "PCB (Printed Circuit Board)",
        "function": "Mechanically supports and electrically connects electronic components.",
        "description": "A board made of non-conductive substrate with copper tracks etched onto it. Components are soldered onto pads. Used in virtually all electronic devices as the main assembly platform.",
        "usage": "Capture the PCB surface showing copper traces and mounted components, then press SCAN TOOL."
    },
}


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


# ==============================
# COLORS & CONSTANTS
# ==============================
WINDOW_W   = 380
CAMERA_W   = 340
CAMERA_H   = 210
BG         = "#f0f0f0"
HEADER_BG  = "#0d2157"
HEADER_FG  = "#ffffff"
FIELD_BG   = "#e4e4e4"
BTN_BG     = "#1565c0"
BTN_HOVER  = "#1976d2"
BTN_FG     = "#ffffff"
LABEL_FG   = "#333333"
SMALL_FG   = "#777777"
BORDER_CLR = "#bbbbbb"

# ==============================
# ROOT WINDOW
# ==============================
root = tk.Tk()
root.title("Tool Identifier System")
root.configure(bg=BG)
root.resizable(False, False)

# ==============================
# HEADER
# ==============================
header_frame = tk.Frame(root, bg=HEADER_BG)
header_frame.pack(fill="x")

tk.Label(
    header_frame,
    text="TOOL IDENTIFIER SYSTEM",
    bg=HEADER_BG,
    fg=HEADER_FG,
    font=("Arial", 13, "bold"),
    pady=12,
    padx=10,
    anchor="center"
).pack(fill="x")

# thin accent line under header
tk.Frame(root, bg="#3a7bd5", height=3).pack(fill="x")

# ==============================
# CAMERA PREVIEW
# ==============================
cam_outer = tk.Frame(root, bg=BORDER_CLR, bd=1, relief="flat")
cam_outer.pack(padx=20, pady=(12, 4))

cam_label = tk.Label(cam_outer, bg="#000000", width=CAMERA_W, height=CAMERA_H)
cam_label.pack()

# Detected Tool subtitle
detected_label = tk.Label(
    root,
    text="Detected Tool",
    bg=BG,
    fg=SMALL_FG,
    font=("Arial", 8)
)
detected_label.pack(anchor="w", padx=22, pady=(2, 4))

# ==============================
# INFO FIELDS
# ==============================
info_frame = tk.Frame(root, bg=BG)
info_frame.pack(fill="x", padx=20)


def make_label(parent, text):
    tk.Label(
        parent,
        text=text,
        bg=BG,
        fg=LABEL_FG,
        font=("Arial", 8, "bold"),
        anchor="w"
    ).pack(anchor="w", pady=(6, 1))


def make_text(parent, height):
    border = tk.Frame(parent, bg=BORDER_CLR, bd=1, relief="flat")
    border.pack(fill="x", pady=(0, 2))
    txt = tk.Text(
        border,
        height=height,
        bg=FIELD_BG,
        relief="flat",
        bd=4,
        font=("Arial", 9),
        state="disabled",
        wrap="word",
        fg="#111111",
        cursor="arrow",
        padx=4,
        pady=3
    )
    txt.pack(fill="x")
    return txt


def make_entry_field(parent):
    border = tk.Frame(parent, bg=BORDER_CLR, bd=1, relief="flat")
    border.pack(fill="x", pady=(0, 2))
    var = tk.StringVar()
    ent = tk.Entry(
        border,
        textvariable=var,
        state="readonly",
        bg=FIELD_BG,
        relief="flat",
        bd=4,
        font=("Arial", 10, "bold"),
        fg="#111111",
        readonlybackground=FIELD_BG
    )
    ent.pack(fill="x")
    return var


# Tool Name
make_label(info_frame, "Tool Name:")
tool_name_var = make_entry_field(info_frame)

# Function
make_label(info_frame, "FUNCTION:")
func_text = make_text(info_frame, 2)

# Description
make_label(info_frame, "DESCRIPTION:")
desc_text = make_text(info_frame, 3)

# How to Use
make_label(info_frame, "HOW TO USE:")
usage_text = make_text(info_frame, 2)

# ==============================
# SCAN BUTTON
# ==============================
btn_frame = tk.Frame(root, bg=BG)
btn_frame.pack(fill="x", padx=20, pady=10)

scan_btn = tk.Button(
    btn_frame,
    text="SCAN TOOL",
    bg=BTN_BG,
    fg=BTN_FG,
    font=("Arial", 11, "bold"),
    relief="flat",
    pady=8,
    cursor="hand2",
    activebackground=BTN_HOVER,
    activeforeground=BTN_FG,
    bd=0
)
scan_btn.pack(fill="x")

# hover effects
scan_btn.bind("<Enter>", lambda e: scan_btn.config(bg=BTN_HOVER))
scan_btn.bind("<Leave>", lambda e: scan_btn.config(bg=BTN_BG))

# ==============================
# SUPPORTED TOOLS PANEL
# ==============================
sup_outer = tk.Frame(root, bg=BORDER_CLR, bd=1, relief="flat")
sup_outer.pack(fill="x", padx=20, pady=(0, 12))

sup_inner = tk.Frame(sup_outer, bg="#e8e8e8")
sup_inner.pack(fill="x")

tk.Label(
    sup_inner,
    text="Supported Tools",
    bg="#e8e8e8",
    fg="#333",
    font=("Arial", 8, "bold"),
    anchor="w"
).pack(anchor="w", padx=8, pady=(4, 2))

tools_text = ", ".join(info["name"] for info in CUSTOM_INFO.values())

tk.Label(
    sup_inner,
    text=tools_text,
    bg="#e8e8e8",
    fg="#555",
    font=("Arial", 7),
    anchor="w",
    justify="left",
    wraplength=WINDOW_W - 60
).pack(anchor="w", padx=8, pady=(0, 6))


# ==============================
# CAMERA & SCAN LOGIC
# ==============================
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
current_frame = None


def set_text(widget, text):
    widget.config(state="normal")
    widget.delete("1.0", "end")
    widget.insert("end", text)
    widget.config(state="disabled")


def show_frame(frame):
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(rgb)
    img = img.resize((CAMERA_W, CAMERA_H), Image.LANCZOS)
    imgtk = ImageTk.PhotoImage(image=img)
    cam_label.imgtk = imgtk
    cam_label.config(image=imgtk, width=CAMERA_W, height=CAMERA_H)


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
        cv2.putText(
            frame,
            f"{cls_name} {conf:.2f}",
            (x1, max(y1 - 6, 12)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (30, 160, 60),
            2
        )
        break

    show_frame(frame)

    if detected_class:
        info = get_object_info(detected_class)
        tool_name_var.set(info["name"])
        set_text(func_text,  info["function"])
        set_text(desc_text,  info["description"])
        set_text(usage_text, info["usage"])
        detected_label.config(text=f"Detected Tool: {detected_class}")
    else:
        tool_name_var.set("")
        set_text(func_text,  "")
        set_text(desc_text,  "No object detected.")
        set_text(usage_text, "Try better lighting, angle, or move closer.")
        detected_label.config(text="Detected Tool: None")


scan_btn.config(command=scan_tool)


def update_camera():
    global current_frame
    ret, frame = cap.read()
    if ret:
        current_frame = frame
        show_frame(frame)
    root.after(30, update_camera)


update_camera()
root.mainloop()

cap.release()
