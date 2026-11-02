#! /usr/bin/env python3
"""
Motion detection using Raspberry Pi Camera Module and Picamera2.
"""
import os
import time

import cv2
import picamera2

from motion_options import MotionOptions, MotionStatus
from get_commands import process_commands
import send_email

from logger import logger

# pylint: disable=I1101
# Module 'cv2' has no '...' member.
# Consider adding this module to extension-pkg-allow-list if you want
# to perform analysis based on run-time introspection of living objects.

def setup() -> tuple[MotionOptions, picamera2.Picamera2] | None:
    """
    Setup the motion detection
    """

    options = MotionOptions.get_motion_options()

    if options is None:
        return None

    # Create the directory to store images if it doesn't exist
    if not os.path.exists(options.image_save_dir):
        os.makedirs(options.image_save_dir)

    # Initialize the camera
    picam2 = picamera2.Picamera2()
    motion_config = picam2.create_still_configuration(main={"size": (640, 480)})
    picam2.configure(motion_config)
    picam2.start()

    return options,picam2

# Threshold 200 doesn't work
# 100 works, but slow motion is detected
# 50 works, pretty well
# 25 works
# min_area up to 15000 works since that's the change area
def detect_motion_ai_camera(options: MotionOptions, picam2: picamera2.Picamera2) -> str | None: # pylint: disable=R0914
    """
    Detect motion using Raspberry Pi Camera Module and Picamera2.

    Args:
        threshold (int): The threshold for detecting changes between frames.
        min_area (int): Minimum contour area to qualify as motion.
    """
    # Capture the first frame
    frame = picam2.capture_array()
    prev_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    prev_gray = cv2.GaussianBlur(prev_gray, (21, 21), 0)

    logger.info("Starting motion check.")

    motion_detected = None
    logged = False

    try:
        while True:
            if ((motion_detected is not None) and
                (time.time() - motion_detected > options.image_delay_seconds)):
                # capture the current image and write it out
                logger.debug("Motion detected at %s, and > %.1f sec has passed",
                      motion_detected, options.image_delay_seconds)
                frame = cv2.cvtColor(picam2.capture_array(), cv2.COLOR_BGR2RGB)
                path = os.path.join(options.image_save_dir, "motion_detected.jpg")
                cv2.imwrite(path, frame)
                return path,os.path.join(options.image_save_dir, "motion_detected_cv2.jpg")

            if motion_detected is not None:
                if not logged:
                    logger.debug("Motion detected at %s, but not in the last %d seconds.",
                                 time.strftime("%I:%M",
                                               time.localtime(motion_detected)),
                                                options.image_delay_seconds)
                    logged = True
                continue

            # Capture the next frame
            frame = picam2.capture_array()

            gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray_frame = cv2.GaussianBlur(gray_frame, (21, 21), 0)

            # Calculate the difference between frames
            frame_delta = cv2.absdiff(prev_gray, gray_frame)

            # Display the frame_delta for debugging
            if options.has_display:
                cv2.imshow("Frame Delta", frame_delta)

            # Apply a binary threshold
            _, thresh = cv2.threshold(frame_delta, options.threshold, 255, cv2.THRESH_BINARY)

            # Dilate the threshold image to fill in holes
            thresh = cv2.dilate(thresh, None, iterations=2)

            contours, _ = cv2.findContours(thresh.copy(),
                                            cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            # Loop through contours and detect motion
            # logger.debug("Found %d contours", len(contours)) # verrrry noisy
            for contour in contours:
                area = cv2.contourArea(contour)
                logger.debug("Contour Area: %s min_area is %s", area, options.min_area)
                if area < options.min_area:
                    continue

                # Get bounding box for the contour
                (x, y, w, h) = cv2.boundingRect(contour) # pylint: disable=C0103
                # Draw rectangle around detected motion
                logger.debug("Motion detected at (%d, %d) with width %d and height %d area %d",
                             x, y, w, w, area)
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

                # write out the current cv2 image
                motion_detected = time.time()
                cv2.imwrite(os.path.join(options.image_save_dir, "motion_detected_cv2.jpg"),
                            cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

            # Display the frames
            if options.has_display:
                cv2.imshow("RGB Camera feed", cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                cv2.imshow("Threshold", thresh)

            # Update previous frame
            prev_gray = gray_frame.copy()

            # if don't have this the preview window will show correctly or refresh
            cv2.waitKey(1)

    except KeyboardInterrupt:
        logger.debug("Motion detection interrupted.")
        picam2.stop()
        cv2.destroyAllWindows()

    return None

def detect_motion(options: MotionOptions, picam2: picamera2.Picamera2):
    """
    Detect motion using Raspberry Pi Camera Module and Picamera2.

    This runs detecting motion in a loop, sending an email with an image when
    there is motion. It never returns.

    Args:
        options: MotionOptions object with motion configuration
        picam2: Picamera2 object
    """

    email_options = send_email.get_email_config()
    status = MotionStatus()

    while True:
        process_commands(email_options, options, status)

        now = time.localtime()
        sleep_minutes = options.time_limit_minutes

        now_hour = now.tm_hour
        if (now_hour >= options.max_hour or now_hour < options.min_hour):
            status.current_hour_out_of_range = True
            logger.info("Sleeping for 10m since current hour out of range. %d < %d <= %d",
                        options.min_hour, now_hour, options.max_hour)
            sleep_minutes = 10
        else:
            image_path, trigger_image = detect_motion_ai_camera(options, picam2)

            send_email.send_image(email_options, image_path, trigger_image,
                                  options.image_delay_seconds)

            status.last_send_timestamp = now

            # wait before sending another email
            logger.info("Sleeping for %d minutes since just sent an email.",
                        options.time_limit_minutes)

        poll_interval_seconds = options.command_polling_minutes * 60
        remaining_seconds = sleep_minutes * 60

        while remaining_seconds > 0:
            interval = min(poll_interval_seconds, remaining_seconds)
            logger.info("Sleeping for %d minutes to poll for commands.", interval // 60)
            time.sleep(interval)
            remaining_seconds -= interval

            if remaining_seconds > 0:
                process_commands(email_options, options, status)

if __name__ == "__main__":
    (config, picam) = setup()

    if config is None:
        logger.error('Missing config in motion.ini')
    elif picam is None:
        logger.error('Camera not initialized')
    else:
        detect_motion(config, picam)
