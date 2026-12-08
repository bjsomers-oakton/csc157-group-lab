# Fitness Tracker

A command-line fitness tracking program for the Oakton CSC157 Group Lab. 

## Group Members
- Kristy Nguyen
- Alexis Waché
- Brian Somers

## What The Program Does
- Lets a user log strength and cardio workouts
- Supports specific strength and cardio workout types, each with their own attributes
- Saves a user's exercise log to a text file so it persists between runs
- Generates summary exercise reports for a chosen number of days

## Files
- `GroupLab_Nguyen_Wache_Somers.py` — main program
- `exercises.txt` — a list of available exercises as (name,type) tuples
- `exercise_log.txt` — a saved workout log (created automatically)

## How to Run the Program
1. Make sure `exercises.txt` is in the same folder as the `GroupLab_Nguyen_Wache_Somers.py` file.
2. There are some dependencies but they should all come pre-installed in the Python standard library
3. Open a terminal in that folder and run: `python GroupLab_Nguyen_Wache_Somers.py`
4. Follow the menu prompts

## Notes
- On the first run (no log file yet) the program starts with an empty `exercises_log.txt`
- Malformed lines in the log file are skipped with a warning.
