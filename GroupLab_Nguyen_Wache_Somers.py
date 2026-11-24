"""
Kristy Nguyen, Alexis Waché, Brian Somers
11/30/2026
CSC157 - Group Lab

Purpose: To provide users with a fitness tracking app that allows users to track their exercise and generate reports based on their exercise logs.

Inputs: Users are able to select from pre-defined exercises that are pre-populated from an input file that the program parses into a list. Attributes such as workout duration and workout type are defined for each log the user enters, which can later be queried when the user requests specific reports.

Outputs: When a user enters an exercise log the program writes this log to a text file so that the log persists between program runs. From this text file, the program can generate useful aggregation reports for the user.

Tests: 
    Test normal user inputs:
        Log one strength and one cardio
        Ensure additional workouts (for multi-session days) are logged
        Try integers and floats as inputs
        Check report totals (confirming total reps, calories, number types, date/time, etc)
        Quit, re-run, and confirm the log persists
        Correct menu routing
    Test boundary and abnormal user inputs:
        Boundary:
            Intensity numbers (0 rejected)
            Sets and rep numbers (0 rejected)
            Minutes (no more than 60)
        Abnormal User Input:
            Non-integers
            Negative values
            Blanks
            Zeroes
            Incorrect Menu Choices
    Test source and destination file errors
        First run
        Incorrect data type / delimiting
        Missing data

"""

from pathlib import Path                    # import path management libraries

FOLDER = Path(__file__).resolve().parent    # set folder path variable
EXERCISES = FOLDER / 'exercises.txt'        # define source file locations
EXERCISE_LOG = FOLDER / 'exercise_log.txt'

exercises = []
exercise_log = {}

class ExerciseLog:                          # create exercise super-class
    def __init__(self, name, minutes, calories, timestamp):
        self._name = name
        self._minutes = minutes
        self._calories = calories
        self._timestamp = timestamp
    def to_log(self):                       # create log method
        pass
    def __str__(self):                      # string dunder
        pass

class Strength(ExerciseLog):                # create strength sub-class 
    def __init__(self, name, minutes, calories, timestamp, sets, reps):
        super().__init__(name, minutes, calories, timestamp)
        self._sets = sets
        self._reps = reps
    def to_log(self):                       # create log method
        pass
    def __str__(self):
        return super().__str__()
    @classmethod                            # class method used to create objects from the exercise_log.txt file
    def from_log(cls, log):
        pass

class Cardio(ExerciseLog):                  # create cardio sub-class
    def __init__(self, name, minutes, calories, timestamp, distance, intensity):
        super().__init__(name, minutes, calories, timestamp)
        self._distance = distance
        self._intensity = intensity
    def to_log(self):                       # create log method
        pass
    def __str__(self):
        return super().__str__()
    @classmethod                            # class method used to create objects from the exercise_log.txt file
    def from_log(cls, log):
        pass


def main():                                 # main driver function
    pass

if __name__ == "__main__":
    main()



"""
Creative feature notes:

In order for the program to be re-usable between program runs and easily extendable the program will reference two different text files:
    exercises.txt
        Defines exercise list to be available for the user
    exercise_log.txt
        Delimited log of exercises used to generate reports.

"""