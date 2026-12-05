## Running Scripts
- Cannot run more than one script at a time that uses the camera
  - Can run `diagnostic.py` in the background of any camera script
- Currently `star_tracker.py` captures an array and then captures a jpeg, one right after another
  - Ideally, we would capture the frame once and save it in the two formats -> developing now in `single-capture.py`
  
## 

## Features to Add
- Enable arguments for `star_tracker.py`
  - exposure time
  - bool for preview window
- Allow `diag.py` to run without temperature sensors (print warning when running without)

## Bugs To Fix
- pkl is empty... for star_tracker
- main diagnostic script only reading from one temperature sensor -> support two sensors
- new line in CSV after ROM for diag, messing with data formatting
- `image-formats.py` -> Syntax Error on line 85, expected 'except' or 'finally' block
