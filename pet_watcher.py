#!/usr/bin/env python3
"""
This is the main script for the pet-watcher project.
"""
import detect_motion
from logger import logger


(config, picam2) = detect_motion.setup()

if config is None:
    logger.error('Missing config in motion.ini')
elif picam2 is None:
    logger.error('Camera not initialized')
else:
    detect_motion.detect_motion(config, picam2)
