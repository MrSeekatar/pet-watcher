# example from the PiCamera pdf, to take a photo
import os
from picamera2 import Picamera2, Preview

picam2 = Picamera2()
camera_config = picam2.create_preview_configuration()
picam2.configure(camera_config)

# Get and print camera type
props = picam2.camera_properties
# for each property, print the name and value
for prop in props:
    print(f"Property name: {prop} = {props[prop]}")

if (os.environ.get("DISPLAY") is not None):
    picam2.start_preview(Preview.DRM)

picam2.start()
picam2.capture_file("test.jpg")
print("Image written to test.jpg")