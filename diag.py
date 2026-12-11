#!/usr/bin/env python3
# ===============================
# CLAUDE-GENERATED CODE
# Modified from:
# https://www.waveshare.com/wiki/Raspberry_Pi_Tutorial_Series:_1-Wire_DS18B20_Sensor
# ===============================
#
# Be sure to enable 1-Wire interface in configuration of Raspberry Pi!
#
"""Raspberry Pi 5 diagnostic monitor: temperature, voltages, throttle state.
"""
import os
import glob
import time

# import argparse
# import csv
import re
import subprocess
from datetime import datetime
from pathlib import Path

folderpath = '/home/farhorizons/Desktop/fh-star-tracker/'
THERMAL_PATH = Path("/sys/class/thermal/thermal_zone0/temp")

# Bit meanings for `vcgencmd get_throttled`
THROTTLE_FLAGS = {
    0: "under-voltage now",
    1: "ARM freq capped now",
    2: "throttled now",
    3: "soft temp limit now",
    16: "under-voltage occurred",
    17: "ARM freq capping occurred",
    18: "throttling occurred",
    19: "soft temp limit occurred",
}

base_dir = '/sys/bus/w1/devices/'

# These two lines mount the device:
os.system('modprobe w1-gpio')
os.system('modprobe w1-therm')

# List your sensors' ROM IDs here for stable columns (find them with: ls /sys/bus/w1/devices/).
# If left empty, the script uses whatever sensors it finds at startup.
SENSOR_IDS = []   # e.g. ["28-0123456789ab", "28-00000abcdef"]

def discover_sensor_ids():
    """Return sorted ROM IDs (folder names) of all DS18B20s currently present."""
    return sorted(Path(p).name for p in glob.glob(base_dir + '28*'))

def read_temp_raw(device_folder):
    with open(device_folder + '/w1_slave', 'r') as f:
        return f.readlines()

def read_temp(device_folder, max_retries=5):
    """Return (temp_c, temp_f), or (None, None) if the sensor is missing/unreadable."""
    if device_folder is None:
        return None, None
    try:
        lines = read_temp_raw(device_folder)
        retries = 0
        while lines[0].strip()[-3:] != 'YES':
            retries += 1
            if retries > max_retries:
                return None, None
            time.sleep(0.2)
            lines = read_temp_raw(device_folder)
        equals_pos = lines[1].find('t=')
        if equals_pos != -1:
            temp_c = float(lines[1][equals_pos + 2:]) / 1000.0
            temp_f = temp_c * 9.0 / 5.0 + 32.0
            return temp_c, temp_f
    except (OSError, IndexError, ValueError):
        pass
    return None, None

def vcgencmd(*args):
    """Run vcgencmd and return stdout, or None on failure."""
    try:
        out = subprocess.run(
            ["vcgencmd", *args], capture_output=True, text=True, timeout=5, check=True
        )
        return out.stdout.strip()
    except (FileNotFoundError, subprocess.SubprocessError):
        return None

def read_temp_c():
    """CPU/SoC temperature in Celsius (sysfs, falls back to vcgencmd)."""
    try:
        return int(THERMAL_PATH.read_text()) / 1000.0
    except (OSError, ValueError):
        out = vcgencmd("measure_temp")  # e.g. temp=48.7'C
        m = re.search(r"temp=([\d.]+)", out or "")
        return float(m.group(1)) if m else None

def read_core_volts():
    """SoC core voltage (the Pi's internal voltage) in volts."""
    out = vcgencmd("measure_volts", "core")  # e.g. volt=0.8800V
    m = re.search(r"volt=([\d.]+)V", out or "")
    return float(m.group(1)) if m else None


def read_pmic_rails():
    """Return a dict of PMIC voltage rails, e.g. {'EXT5V_V': 4.95, ...}.

    EXT5V_V is the 5V input supply as seen by the PMIC - the best indicator
    of a weak power adapter or cable.
    """
    out = vcgencmd("pmic_read_adc")
    rails = {}
    for name, val in re.findall(r"(\w+_V)\s+volt\(\d+\)=([\d.]+)V", out or ""):
        rails[name] = float(val)
    return rails

def read_throttle_state():
    """Decode get_throttled into a list of active flag descriptions."""
    out = vcgencmd("get_throttled")  # e.g. throttled=0x50005
    m = re.search(r"0x([0-9a-fA-F]+)", out or "")
    if not m:
        return None
    value = int(m.group(1), 16)
    return [desc for bit, desc in THROTTLE_FLAGS.items() if value & (1 << bit)]

def fmt(value, spec):
    return format(value, spec) if value is not None else "n/a"

sensor_ids = SENSOR_IDS or discover_sensor_ids()
if not sensor_ids:
    print("Warning: no DS18B20 sensors found; logging system stats only.")

curr = datetime.now().strftime("%Y-%m-%d_%H%M%S")
filepath = folderpath + "logs/" + curr + ".csv"
with open(filepath, "w") as f:
    header = "Timestamp,Temp_C_(Core),Core_V,Ext5V_V,Throttle"
    header += "".join(f",{sid}_C,{sid}_F" for sid in sensor_ids)
    f.write(header + "\n")

    while True:
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        temp = read_temp_c()
        core = read_core_volts()
        ext5v = read_pmic_rails().get("EXT5V_V")
        throttle = read_throttle_state()
        throttle_str = ";".join(throttle) if throttle is not None else "n/a"

        row = f"{timestamp},{fmt(temp, '.2f')},{fmt(core, '.2f')},{fmt(ext5v, '.2f')},{throttle_str}"
        for sid in sensor_ids:
            folder = base_dir + sid
            temp_c, temp_f = read_temp(folder if os.path.isdir(folder) else None)
            row += f",{fmt(temp_c, '.2f')},{fmt(temp_f, '.2f')}"

        f.write(row + "\n")
        f.flush()
        time.sleep(2)
