# sample to detect blue, hacked up
import cv2 as cv
import numpy as np
import picamera2
# cap = cv.VideoCapture(0, cv.CAP_V4L)
# camera = "/base/axi/pcie@120000/rp1/i2c@88000/imx500@1a"
# pipeline = "libcamerasrc camera-name=%s ! video/x-raw,width=640,height=480,framerate=10/1,format=RGBx ! videoconvert ! videoscale ! video/x-raw,width=640,height=480,format=BGR ! appsink" % (camera)
# cap = cv.VideoCapture(pipeline, cv.CAP_GSTREAMER)

# if not cap.isOpened():
#     print("Cannot open camera")
#     exit()

picam2 = picamera2.Picamera2()
# picam2.configure(picam2.create_preview_configuration(main={"format": 'XRGB8888', "size": (640, 480)}))
motion_config = picam2.create_preview_configuration(main={"format": 'XRGB8888', "size": (640, 480)})
picam2.configure(motion_config)
picam2.start()

while(1):

    # Take each frame
    # _, frame = cap.read()
    frame = picam2.capture_array()
    if frame is None:
        print("Error: No frame captured.")
        break
    cv.imshow("Camera Feed", frame)

    # Convert BGR to HSV
    hsv = cv.cvtColor(frame, cv.COLOR_BGR2HSV)

    # define range of blue color in HSV
    lower_blue = np.array([110,50,50])
    upper_blue = np.array([130,255,255])

    # Threshold the HSV image to get only blue colors
    mask = cv.inRange(hsv, lower_blue, upper_blue)

    # Bitwise-AND mask and original image
    res = cv.bitwise_and(frame,frame, mask= mask)

    # cv.imshow('frame',frame)
    cv.imshow('2 mask for result',mask)
    cv.imshow('3 result',res)
    k = cv.waitKey(5) & 0xFF
    if k == 27:
        break

cv.destroyAllWindows()