"""
Filename: image-formats.py
Author: Katie Jiang
Date: 2026-12-05
Description:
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

# ==================================================
# HELPER FUNCTIONS
# ==================================================

def preview_qtgl():
    camera_config = picam2.create_preview_configuration()
    picam2.configure(camera_config)
    picam2.start_preview(Preview.QTGL)

def set_img_quality(qlty = 90, compression = 1):
    """Set jpeg quality (0-95) and png compression level (0-9)
    Call before picam2.start()
    """
    # Some data validation...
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

def to_png(fname, req):
    """Save photo as png"""
    meta = req.get_metadata()
    img = req.make_image("main")
    img_path = filepath + "photos/" + fname + ".png"
    picam2.helpers.save(img, meta, img_path)
    print("PNG Image Successfully Captured")

def to_dng(fname, req):
    """Save raw photo as DNG"""
    dng_path = filepath + "photos/" + fname + ".dng"
    req.save_dng(dng_path)
    # req.save("raw", filepath + "photos/" + fname + "_v2")
    print("DNG Image Successfully Captured")

# Capture image as numpy array saved to text
def to_np(fname, req):
    """Save photo as numpy array in txt file"""
    raw_buf = req.make_array("raw")
    print(f"Array shape: {raw_buf.shape}")
    print("Printing truncated numpy array...")
    print(raw_buf)
    txtfile_path = filepath + "photos/" + fname + ".txt"
    print("Numpy Array Successfully Captured")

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
camera_config = picam2.create_still_configuration(
        raw={'unpacked': 'SRGGB12', 'size': (4056, 3040)}
)

picam2.configure(camera_config)
# picam2.start_preview(Preview.QTGL)
set_img_quality(95, 0) # highest quality, no compression

# Start camera
try:
    picam2.start()
    time.sleep(5) # Preview delay
    curr = datetime.now().strftime("%Y-%m-%d %H%M%S")   # Grab datetime for file naming
    cam_stride = picam2.stream_configuration("raw")["stride"]
    print(f"Raw stride: {cam_stride}")
    request = picam2.capture_request()
    to_jpeg(str(curr), request)    # Capture image as jpg
    to_pkl(str(curr), request)
    to_np(str(curr), request)
    to_dng(str(curr), request)
    request.release()
except KeyboardInterrupt:
    pass
