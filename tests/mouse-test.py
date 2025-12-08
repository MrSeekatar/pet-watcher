# sample cv2 sample to draw rectangles and circles on the screen
import numpy as np
import cv2 as cv

drawing = False # true if mouse is pressed
mode = True # if True, draw rectangle. Press 'm' to toggle to curve
ix,iy = -1,-1
prev_x, prev_y = -1, -1

print('cv optimized', cv.useOptimized())

# mouse callback function
def draw_circle(event,x,y,flags,param):
    global ix,iy,prev_x,prev_y,drawing,mode

    if event == cv.EVENT_LBUTTONDOWN:
        drawing = True
        ix,iy = x,y

    elif event == cv.EVENT_MOUSEMOVE:
        if drawing == True:
            if mode == True:
                if prev_x != -1 and prev_y != -1:
                    cv.rectangle(img,(ix,iy),(prev_x,prev_y),(0,0,0),1)
                cv.rectangle(img,(ix,iy),(x,y),(0,255,0),1)
                prev_x, prev_y = x, y
            else:
                cv.circle(img,(x,y),5,(0,0,255),1)

    elif event == cv.EVENT_LBUTTONUP:
        drawing = False
        if mode == True:
            cv.rectangle(img,(ix,iy),(x,y),(0,255,0),1)
            prev_x, prev_y = -1, -1
        else:
            cv.circle(img,(x,y),5,(0,0,255),1)

img = np.zeros((512,512,3), np.uint8)
cv.namedWindow('image')
cv.setMouseCallback('image',draw_circle)

while(1):
    cv.imshow('image',img)
    k = cv.waitKey(1) & 0xFF
    if k == ord('m'):
        mode = not mode
    elif k == 27:
        break

cv.destroyAllWindows()