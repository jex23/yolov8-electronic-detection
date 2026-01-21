import cv2

def list_available_cameras(max_index=10):
    available_cameras = []

    for index in range(max_index):
        cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
        if cap.isOpened():
            ret, _ = cap.read()
            if ret:
                available_cameras.append(index)
            cap.release()

    return available_cameras


if __name__ == "__main__":
    cameras = list_available_cameras()

    if cameras:
        print("Available cameras found:")
        for cam in cameras:
            print(f"Camera index: {cam}")
    else:
        print("No cameras found.")
