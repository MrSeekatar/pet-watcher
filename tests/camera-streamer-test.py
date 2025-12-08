import cv2

print(cv2.getBuildInformation())

# cap = cv2.VideoCapture(2)
# cap = cv2.VideoCapture(f'v4l2src device=/dev/video0 io-mode=2 ! image/jpeg, width=(int)3840, height=(int)2160 !  nvjpegdec ! video/x-raw, format=I420 ! appsink', cv2.CAP_GSTREAMER)
cap = cv2.VideoCapture(0, cv2.CAP_V4L)

if not cap.isOpened():
    print("Error: Could not open video capture")
else:
    print("Camera opened successfully")

cap.release()