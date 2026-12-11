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

# Capture image as numpy array saved as pickle
def to_pkl(fname, req):
    """Save photo as numpy array in pickle"""
    raw_buf = req.make_array("raw")
    # print(f"Array shape: {raw_buf.shape}")
    # print("Printing truncated numpy array...")
    # print(raw_buf)
    pickle_path = filepath + "photos/" + fname + ".pkl"
    with open(pickle_path, 'wb') as file:
        pickle.dump(raw_buf, file, -1) # Pickle the list using the highest protocol available.
    print("Numpy Array Successfully Captured as Pickle")

# ============================================================
# CONFIGURATION
# ============================================================
# 1 sec, 1/3 , 1/10, 1/30
# exposure_s = (1/10)
# exposure_us = exposure_s * 1_000_000
# HQ Camera Module does not support autofocus
# Attempting to set the af control will fail.
ctrls_1 = {
    "AeEnable": False, # no autoexposure
    "AwbEnable": False, # no auto white balance
    "AnalogueGain": 1.0,
    # max + min time (us) that sensor can take to deliver a frame
    "NoiseReductionMode": 0, # draft.NoiseReductionModeEnum.Off
    "Sharpness": 0.0,
    # HDR mode is disabled by default
    "ExposureTime": 1*1_000_000,
    "FrameDurationLimits": (1_000_000 + 1000, 1_000_000 + 1000),
}

ctrls_1_3 = {
    "AeEnable": False, # no autoexposure
    "AwbEnable": False, # no auto white balance
    "AnalogueGain": 1.0,
    # max + min time (us) that sensor can take to deliver a frame
    "NoiseReductionMode": 0, # draft.NoiseReductionModeEnum.Off
    "Sharpness": 0.0,
    # HDR mode is disabled by default
    "ExposureTime": (1_000_000//3),
    "FrameDurationLimits": ((1_000_000//3) + 1000, (1_000_000//3) + 1000),
}

ctrls_1_10 = {
    "AeEnable": False, # no autoexposure
    "AwbEnable": False, # no auto white balance
    "AnalogueGain": 1.0,
    # max + min time (us) that sensor can take to deliver a frame
    "NoiseReductionMode": 0, # draft.NoiseReductionModeEnum.Off
    "Sharpness": 0.0,
    # HDR mode is disabled by default
    "ExposureTime": (1_000_000//10),
    "FrameDurationLimits": ((1_000_000//10) + 1000, (1_000_000//10) + 1000),
}

ctrls_1_30 = {
    "AeEnable": False, # no autoexposure
    "AwbEnable": False, # no auto white balance
    "AnalogueGain": 1.0,
    # max + min time (us) that sensor can take to deliver a frame
    "NoiseReductionMode": 0, # draft.NoiseReductionModeEnum.Off
    "Sharpness": 0.0,
    # HDR mode is disabled by default
    "ExposureTime": (100000//3),
    "FrameDurationLimits": ((100000//3) + 1000, (100000//3) + 1000),
}


camera_config = picam2.create_still_configuration(
        raw={'unpacked': 'SRGGB12', 'size': (4056, 3040)}
)
picam2.configure(camera_config)
print("Camera configured:")
print(picam2.camera_configuration()['raw'])
# SBGGR16, (4056, 3040), stride = 8128
set_img_quality(95, 0) # highest quality, no compression
picam2.set_controls(ctrls_1_30);

# ============================================================
# MAIN LOOP
# ============================================================

# Start camera
try:
    picam2.start()
    while True:
        # curr = datetime.now().strftime("%Y-%m-%d %H%M%S")   # Grab datetime for file naming

        # 1/30 Second Exposure
        picam2.set_controls(ctrls_1_30);
        time.sleep(4) # Interval in seconds
        request = picam2.capture_request()
        to_jpeg(str(datetime.now().strftime("%Y-%m-%d %H%M%S")) + "_1-30", request)    # Capture image as jpg
        to_pkl(str(datetime.now().strftime("%Y-%m-%d %H%M%S")) + "_1-30", request)
        request.release()

        # 1/10 Second Exposure
        picam2.set_controls(ctrls_1_10);
        time.sleep(4) # Interval in seconds
        request = picam2.capture_request()
        to_jpeg(str(datetime.now().strftime("%Y-%m-%d %H%M%S")) + "_1-10", request)    # Capture image as jpg
        to_pkl(str(datetime.now().strftime("%Y-%m-%d %H%M%S")) + "_1-10", request)
        request.release()

        # 1/3 Second Exposure
        picam2.set_controls(ctrls_1_3);
        time.sleep(4) # Interval in seconds
        request = picam2.capture_request()
        to_jpeg(str(datetime.now().strftime("%Y-%m-%d %H%M%S")) + "_1-3", request)    # Capture image as jpg
        to_pkl(str(datetime.now().strftime("%Y-%m-%d %H%M%S")) + "_1-3", request)
        request.release()

        # 1 Second Exposure
        picam2.set_controls(ctrls_1);
        time.sleep(4) # Interval in seconds
        request = picam2.capture_request()
        to_jpeg(str(datetime.now().strftime("%Y-%m-%d %H%M%S")) + "_1-1", request)    # Capture image as jpg
        to_pkl(str(datetime.now().strftime("%Y-%m-%d %H%M%S")) + "_1-1", request)
        request.release()

        picam2.set_controls(ctrls_1_30);
        time.sleep(4) # Interval in seconds
except KeyboardInterrupt:
    pass
finally:
    picam2.stop()
    picam2.close()
