"""
Kristy Nguyen, Alexis Waché, Brian Somers
12/07/2026
CSC157 - Group Lab

Purpose: To provide users with a fitness tracking app that allows users to track their exercise and generate reports based on their exercise logs.

Inputs: Users are able to select from pre-defined exercises that are pre-populated from an input file that the program parses into a list. 
Attributes such as workout duration and workout type are defined for each log the user enters, which can later be queried when the user requests specific reports.

Outputs: When a user enters an exercise log the program writes this log to a text file so that the log persists between program runs. 
From this text file, the program can generate useful aggregation reports for the user.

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
import math                                 # used for input validation for floats
from pathlib import Path                    # import path management libraries
from datetime import datetime, timedelta               # datetime used for report generation


FOLDER_PATH = Path(__file__).resolve().parent         # Path object pointing to the current directory which contains this script
EXERCISES_PATH = FOLDER_PATH / 'exercises.txt'        # Path object pointing to the exercises.txt file
EXERCISE_LOG_PATH = FOLDER_PATH / 'exercise_log.txt'  # Path object pointing to the exercise_log.txt file

# terminal formatting
BLUE = "\033[38;5;27m"
LIGHT_BLUE = "\033[38;5;75m"
BOLD = "\033[1m"
RESET = "\033[0m"

# List of (exercise_name, exercise_type) tuples to be loaded from exercises.txt
# Example: [("Push-ups","strength"),("Running","cardio")]
exercises = []

#Dictionary which tracks exercise (Strength/Cardio) objects per day
# Example: {"2026-12-07": [strength_object, strength_object], "2026-12-02": [strength_object]}
exercise_log = {}

class ExerciseLog:                          # create exercise superclass
    def __init__(self, name, minutes, calories, timestamp):
        self._name = name
        self._minutes = minutes
        self._calories = calories
        self._timestamp = timestamp
    def to_log(self):                       # create log method
        raise NotImplementedError           # subclass methods are expected to override superclass
    def __str__(self):                      # string dunder method
        raise NotImplementedError           # subclass methods are expected to override superclass
    @property
    def name(self):
        return self._name

    @property
    def minutes(self):
        return self._minutes

    @property
    def calories(self):
        return self._calories

    @property
    def timestamp(self):
        return self._timestamp

class Strength(ExerciseLog):                # create strength subclass 
    def __init__(self, name, minutes, calories, timestamp, sets, reps):
        super().__init__(name, minutes, calories, timestamp)    # call the parent constructor to set the shared attributes
        self._sets = sets
        self._reps = reps
    def to_log(self):                       # create log method
        return f"strength|{self._name}|{self._minutes}|{self._calories}|{self._timestamp}|{self._sets}|{self._reps}"
    
    @property
    def sets(self):
        return self._sets

    @property
    def reps(self):
        return self._reps

    def __str__(self):                      # custom __str__ for Strength objects
        return (f"Strength | name = {self._name} | minutes = {self._minutes} | "
                f"calories = {self._calories} | timestamp = {self._timestamp} | "
                f"sets = {self._sets} | reps = {self._reps}")
    
    @classmethod                            # class method used to create objects from the exercise_log.txt file
    def from_log(cls, log_line):
        """
        Create a Strength object from a single line of exercise_log.txt.
        
        Expected format (pipe-delimited)
            strength|name|minutes|calories|timestamp|sets|reps
        
        The first line element, "strength", is known implicitly because Strength.from_log() is being called.
        """
        log_line_elements = log_line.strip().split('|')
        return cls(log_line_elements[1], int(log_line_elements[2]), int(log_line_elements[3]), log_line_elements[4], int(log_line_elements[5]), int(log_line_elements[6]))

class Cardio(ExerciseLog):                  # create cardio subclass
    def __init__(self, name, minutes, calories, timestamp, distance, intensity):
        super().__init__(name, minutes, calories, timestamp)    # call the parent constructor to set the shared attributes
        self._distance = distance
        self._intensity = intensity
    def to_log(self):                       # create log method
        return f"cardio|{self._name}|{self._minutes}|{self._calories}|{self._timestamp}|{self._distance}|{self._intensity}"
    def __str__(self):                      # custom __str__ for Cardio objects
        return (f"Cardio | name = {self._name} | minutes = {self._minutes} | "
                f"calories = {self._calories} | timestamp = {self._timestamp} | "
                f"distance = {self._distance} | intensity = {self._intensity}")

    @property
    def distance(self):
        return self._distance

    @property
    def intensity(self):
        return self._intensity

    @classmethod                            # class method used to create objects from the exercise_log.txt file
    def from_log(cls, log_line):
        """
        Create a Cardio object from a single line of exercise_log.txt.
        
        Expected format (pipe-delimited)
            cardio|name|minutes|calories|timestamp|distance|intensity
        
        The first line element, "cardio", is known implicitly because Cardio.from_log() is being called.
        """
        log_line_elements = log_line.strip().split('|')
        return cls(log_line_elements[1], int(log_line_elements[2]), int(log_line_elements[3]), log_line_elements[4], float(log_line_elements[5]), int(log_line_elements[6]))

# CONSTANTS below as stated in proposal
MAX_MINUTES = 60        # "Minutes (no more than 60)"
MAX_INTENSITY = 5       # "Intensity (1-5)"
"""
FYI team: The timestamp is kept as text/string, not a datetime object. The log is grouped by day (proposal: 
"The dictionary maps each day to a list"), so a timestamp only has to group by day and sort by day. 
'YYYY-MM-DD HH:MM' text does both: the first 10 characters are the day, and this format sorts in date
order because the year comes first and every part is zero padded. It is also exactly what gets saved to exercise_log.txt, 
so nothing has to be converted. A datetime object would only be worth it for date math, like weekly totals.
"""
TIMESTAMP_FORMAT = '%Y-%m-%d %H:%M'

# FILE MANAGEMENT FUNCTIONS
def load_exercises(path):
    """
    Reads exercises.txt and returns a list of (exercise_name, exercise_type) tuples.
    The expected format per line is (exercise_name,exercise_type)
    Validation: blank lines are skipped, extra spaces are removed.
    """
    exercises_list  = []

    # missing file handling - if exercises.txt is not present, return an empty list
    if not path.exists():
        print(f"{path.name} not found. Starting with an empty exercises list.")
        return exercises_list

    # here we open the expected exercises.txt file; the path object EXERCISES_PATH points to 'exercises.txt' in the current directory
    with path.open('r', encoding='utf-8') as input_file:
        for line in input_file:
            line = line.strip()     # remove leading or trailing whitespace
            if line == "":          # skip blank lines, if present
                continue

            line_items = line.split(",") # split input line on comma separator
            exercise_name = line_items[0].strip() # assign the first item to exercise_name, remove any leading or trailing whitespace
            exercise_type = line_items[1].strip() # assign the second item to exercise_type, remove any leading or trailing whitespace

            exercises_list.append((exercise_name, exercise_type))

    #print(f"Loaded {len(exercises_list)} exercises from {path}. Exercises list was as follows {exercises_list}.")

    return exercises_list

def load_log(path):
    """Reads the exercise_log.txt file and returns a dictionary of {day: [exercise objects]}. There can be multiple exercise objects on a given day."""

    exercise_sessions = {}

    # missing file handling - if exercise_log.txt is not present, return an empty dictionary
    if not path.exists():
        print(f"{path.name} not found. Starting with an empty log.")
        return exercise_sessions

    with path.open('r', encoding='utf-8') as input_file:
        for i, line in enumerate(input_file, start=1):
            line = line.strip()     # remove leading or trailing whitespace
            if line == "":          # skip blank lines, if present
                continue

            # add line-level error handling to gracefully handle malformed data after the strength/cardio identifier
            try:
                log_line_elements = line.split('|')
                strength_or_cardio = log_line_elements[0]
                if strength_or_cardio == 'strength':
                    entry = Strength.from_log(line)
                elif strength_or_cardio == 'cardio':
                    entry = Cardio.from_log(line)
                else:
                    print(f"Warning: log line no. {i} was not identified as strength or cardio. ")
                    continue        # skip unknown lines (neither a strength or cardio-prefixed log line entry)

                day = entry.timestamp[:10]         # day is first 10 characters of timestamp string; format YYYY-MM-DD
                if day not in exercise_sessions:    # if we're seeing the day for the first time, create an empty list to append Strength or Cardio exercise objects to 
                    exercise_sessions[day] = []     
                exercise_sessions[day].append(entry)
            except (ValueError, IndexError) as error:
                print(f"Warning: skipping malformed log line no. {i} due to: {error}")
                continue

    #print(f"Loaded exercise log.") 
    return exercise_sessions

def save_log(path, exercise_log):
    """Writes the exercise_log dictionary to the exercise_log.txt output file."""
    with path.open('w', encoding='utf-8') as output_file:
        for day in sorted(exercise_log):    # sorts the days to keep them in order (oldest to newest)
            for entry in exercise_log[day]:
                output_file.write(entry.to_log() + '\n')

# PROGRAM FLOW menus and input validation
def main():
    """Load the saved data, then repeat the main menu until the user exits."""
    print(f'\n {LIGHT_BLUE}{BOLD}***** FITNESS TRACKER *****{RESET} ')
 
    """
    The outline already created the empty list "exercises" and the empty dictionary "exercise_log". 
    extend() and update() fill those same objects.
    """
    exercises.extend(load_exercises(EXERCISES_PATH))
    exercise_log.update(load_log(EXERCISE_LOG_PATH))
 
    """
    Proposal: "An initial While loop allows the user to choose whether to log an exercise, generate a report or exit." The loop runs until "running" is
    set to False, so Exit is the only way out.
    """
    running = True
    while running:
        print('\nMAIN MENU')
        print('1. Log an exercise')
        print('2. View report')
        print('3. Exit')
        """
        Proposal: "Handle exceptions gracefully, notifying the user of the exception type and returning to the main menu." 
        Any error inside the try block is caught here, its type is printed, and the loop continues.
        """
        try:
            choice = get_int('Choose an option: ', 1, 3)
            # Proposal: "if/elif chain that routes each main menu choice"
            if choice == 1:
                log_exercise(exercises, exercise_log)
            elif choice == 2:
                show_report(exercise_log)   
            else:
                running = False
        except Exception as error:
            print(f'Something went wrong ({type(error).__name__}): {error}')
            print('Returning to the main menu.')
 
    print('Goodbye!')
 
 
# INPUT VALIDATION
def get_int(prompt, low, high=None):
    """
    Ask until the user types a whole number from low to high.
    high=None means there is no upper limit (used for calories, sets, reps).
    Proposal: "While loops repeat each question until the input is valid."
    """
    while True:
        try:
            value = int(input(prompt))
        except ValueError:      # letters, decimals and blanks all land here
            print('  Please enter a WHOLE number integer.')
            continue            # skip the range check and ask again
        if value < low:         # catches zeroes and negatives
            print(f'  Must be at least {low}.')
        elif high is not None and value > high:
            print(f'  Must be no more than {high}.')
        else:
            return value        # valid: leave the loop and hand the number back
 
 
def get_float(prompt):
    """
    Same idea as get_int, but decimals are allowed. 
    Only distance uses this, because it is the one input the proposal lists as a float.
    """
    while True:
        try:
            value = float(input(prompt))
        except ValueError:
            print('  Please enter a number, for example 3 or 2.5.')
            continue
        if not math.isfinite(value) or value <= 0:
            print('  Must be a *finite* number greater than 0.')
        else:
            return value
 
 
# LOGGING AN EXERCISE
def log_exercise(exercises, exercise_log):
    """
    Ask for one workout, create a Strength or Cardio object, file it under today's date in the dictionary, and save the dictionary to the file.
    The list and dictionary are passed in as parameters so it is clear exactly what data this function reads and changes.
    """
    print('\nWORKOUT TYPE')
    print('1. Strength')
    print('2. Cardio')
    if get_int('Choose a type: ', 1, 2) == 1:
        kind = 'strength'
    else:
        kind = 'cardio'
 
    # List comprehension keeps exercises matching chosen type; keep only the exercise names whose kind matches the chosen type.
    choices = [name for name, ex_kind in exercises if ex_kind == kind] 
    if not choices:     # an empty list would leave the next question with no valid answer
        print(f'No {kind} exercises are listed in exercises.txt.')
        return
 
    """
    Proposal: "for-loop with enumerate to list out names of all exercises" and "the user's menu number is used as an index into the list." 
    enumerate numbers the list from 1 for the user. Python lists start at 0, so the chosen number minus 1 is the index.
    """
    print(f'\n{kind.upper()} EXERCISES')
    for number, name in enumerate(choices, start=1):
        print(f'{number}. {name}')
    name = choices[get_int('Choose an exercise: ', 1, len(choices)) - 1]
 
    minutes = get_int(f'Minutes (1 to {MAX_MINUTES}): ', 1, MAX_MINUTES)
    calories = get_int('Calories burned: ', 1)
    timestamp = datetime.now().strftime(TIMESTAMP_FORMAT)   # proposal: "default time stamp", strftime turns a date and time into text.
 
    # Proposal: "Based on object type, provide required inputs."
    if kind == 'strength':
        sets = get_int('Sets: ', 1)             # 1 minimum: "Sets and rep numbers (0 rejected)"
        reps = get_int('Reps per set: ', 1)
        entry = Strength(name, minutes, calories, timestamp, sets, reps)
    else:
        distance = get_float('Distance (miles): ')
        intensity = get_int(f'Intensity (1 to {MAX_INTENSITY}): ', 1, MAX_INTENSITY)
        entry = Cardio(name, minutes, calories, timestamp, distance, intensity)
 
    """
    Proposal: "The dictionary maps each day to a list ... updated (appended) each time an exercise is logged ... and written back to the file."
    The first entry of a day needs a new empty list; later entries that day are appended to the same list, which is how multi-session days work.
    """
    day = timestamp[:10]                # 'YYYY-MM-DD'
    if day not in exercise_log:
        exercise_log[day] = []
    exercise_log[day].append(entry)
    save_log(EXERCISE_LOG_PATH, exercise_log) 
 
    print(f'Logged: {entry}')           

# GENERATING AND DISPLAYING THE REPORT
def show_report(exercise_log):
    days = get_int('\nHow many days would you like to view a report on? ', 1) # prompt user to indicate number of days they want a report for
    cutoff = (datetime.now() - timedelta(days=days - 1)).strftime('%Y-%m-%d') # calculate the cut off date
    cardio = {} # {name: [minutes, calories, distance, intensity, count]}
    strength = {} # {name: [minutes, calories, sets, reps, count]}
    days_with_exercise = 0 # counter for % exercise calcs
    strength_calories = 0
    strength_minutes = 0
    strength_sets = 0
    strength_reps = 0
    strength_count = 0
    cardio_calories = 0
    cardio_minutes = 0
    cardio_distance = 0
    cardio_intensity = 0
    cardio_count = 0

    for day, entries in exercise_log.items():
        if day < cutoff:
            continue
        days_with_exercise += 1
        for log in entries:
            if isinstance(log, Cardio):
                entry = cardio.setdefault(log.name, [0, 0, 0, 0, 0])
                entry[0] += log.minutes
                entry[1] += log.calories
                entry[2] += log.distance
                entry[3] += log.intensity
                entry[4] += 1
            else:
                entry = strength.setdefault(log.name, [0, 0, 0, 0, 0])
                entry[0] += log.minutes
                entry[1] += log.calories
                entry[2] += log.sets
                entry[3] += log.reps * log.sets
                entry[4] += 1
    print(f"\n{LIGHT_BLUE}{BOLD}***** CARDIO EXERCISES PAST {days} DAYS *****{RESET}")
    print(f"{BLUE}{'Exercise':<15}{'Minutes':>10}{'Calories':>10}{'Distance':>10}{'Intensity':>10}{'# of times':>15}{RESET}")
    for name, (minutes, calories, distance, intensity, count) in sorted(cardio.items()):
        print(f"{name:<15}{minutes:>10}{calories:>10}{distance:>10.2f}{intensity / count:>10.2f}{count:>15}")
        cardio_minutes += minutes
        cardio_calories += calories
        cardio_distance += distance
        cardio_intensity += intensity
        cardio_count += count
    avg = cardio_intensity / cardio_count if cardio_count else 0.0
    print()
    print(f"{BOLD}{'Total Cardio':<15}{cardio_minutes:>10}{cardio_calories:>10}{cardio_distance:>10.2f}{avg:>10.2f} (average) {cardio_count:>4}{RESET}")
    print(f"\n{LIGHT_BLUE}{BOLD}***** STRENGTH EXERCISES PAST {days} DAYS *****{RESET}")
    print(f"{BLUE}{'Exercise':<15}{'Minutes':>10}{'Calories':>10}{'Sets':>10}{'Reps':>10}{'# of times':>15}{RESET}")
    for name, (minutes, calories, sets, reps, count) in sorted(strength.items()):
        print(f"{name:<15}{minutes:>10}{calories:>10}{sets:>10}{reps:>10}{count:>15}")
        strength_minutes += minutes
        strength_calories += calories
        strength_sets += sets
        strength_reps += reps
        strength_count += count
    print()
    print(f"{BOLD}{'Total Strength':<15}{strength_minutes:>10}{strength_calories:>10}{strength_sets:>10}{strength_reps:>10}{strength_count:>15}{RESET}")
    print(f"\n{LIGHT_BLUE}{BOLD}***** EXERCISE SUMMARY OF THE PAST {days} DAYS *****{RESET}")
    print(f"Total Hours of Exercise: {(strength_minutes + cardio_minutes) / 60:.2f}")
    print(f"Total Calories Burned: {strength_calories + cardio_calories}")
    print(f"Percentage of Days Exercised: {days_with_exercise / days * 100:.2f} % ")
    print(f"Total # of exercises: {strength_count+cardio_count}")


"""
Report composition:
    Ask for number of days they would like the report run on:
        Table of exercises performed in past [] days (with number of times, duration and total calories by exercise type)
        Total calories, duration and calories and % of days exercised in past [] days

"""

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