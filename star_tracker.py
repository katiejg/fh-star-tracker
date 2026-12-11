"""
Filename: main.py
Author: Katie Jiang
Date: 2026-11-21
Description: Intended start up script. Captures jpg/pkl image every ~second until interrupted.
"""

import sys
import os
import pickle # want to dump numpy array as pickle
from picamera2 import Picamera2, Preview
import numpy as np
import time
from datetime import datetime

picam2 = Picamera2()
# TODO: Change the file path to where the photos directory is located on the system
# Use `realpath file` in terminal
filepath = '/home/farhorizons/Desktop/fh-star-tracker/'

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def set_img_quality(qlty = 90, compression = 1): # default values from PiCamera2
    """Set jpeg quality (0-95) and png compression level (0-9)
    Call before picam2.start()
    """
    if (qlty < 0 or qlty > 95):
        return
    if (compression > 9 or compression < 0):
        return
    picam2.options["quality"] = qlty
    picam2.options["compression_level"] = compression

def to_jpeg(fname, req):
    """Save photo as jpeg/jpg"""
    meta = req.get_metadata()
    img = req.make_image("main")
    img_path = filepath + "photos/" + fname + ".jpg"
    picam2.helpers.save(img, meta, img_path)
    print("JPG Image Successfully Captured")

def to_dng(fname, req):
    """Save raw photo as DNG"""
    dng_path = filepath + "photos/" + fname + ".dng"
    req.save_dng(dng_path)
    # req.save("raw", filepath + "photos/" + fname + "_v2")
    print("DNG Image Successfully Captured")

# Capture image as numpy array saved as pickle
def to_pkl(fname, req):
    """Save photo as numpy array in pickle"""
    raw_buf = req.make_array("raw")
    print(f"Array shape: {raw_buf.shape}")
    print("Printing truncated numpy array...")
    print(raw_buf)
    pickle_path = filepath + "photos/" + fname + ".pkl"
    with open(pickle_path, 'wb') as file:
        pickle.dump(raw_buf, file, -1) # Pickle the list using the highest protocol available.
    print("Numpy Array Successfully Captured as Pickle")

# ============================================================
# CONFIGURATION
# ============================================================

exposure_s = 1 # 1 second
exposure_us = exposure_s * 1_000_000
# HQ Camera Module does not support autofocus
# Attempting to set the af control will fail.
ctrls = {
    "AeEnable": False, # no autoexposure
    "AwbEnable": False, # no auto white balance
    "ExposureTime": exposure_us,
    "AnalogueGain": 1.0,
    # max + min time (us) that sensor can take to deliver a frame
    "FrameDurationLimits": (exposure_us + 1000, exposure_us + 1000),
    "NoiseReductionMode": 0, # draft.NoiseReductionModeEnum.Off
    "Sharpness": 0.0,
    # HDR mode is disabled by default
}

camera_config = picam2.create_still_configuration(
        raw={'unpacked': 'SRGGB12', 'size': (4056, 3040)}
)
picam2.configure(camera_config)
print("Camera configured:")
print(picam2.camera_configuration()['raw'])
# SBGGR16, (4056, 3040), stride = 8128
set_img_quality(95, 0) # highest quality, no compression
picam2.set_controls(ctrls);

# ============================================================
# MAIN LOOP
# ============================================================

# Start camera
try:
    picam2.start()
    while True:
        # TODO: get fractional seconds
        curr = datetime.now().strftime("%Y-%m-%d %H%M%S")   # Grab datetime for file naming
        request = picam2.capture_request()
        to_jpeg(str(curr), request)    # Capture image as jpg
        to_pkl(str(curr), request)
        request.release()
        time.sleep(exposure_s) # Interval
except KeyboardInterrupt:
    pass
