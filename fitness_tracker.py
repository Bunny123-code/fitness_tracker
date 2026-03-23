import os, csv, difflib, requests, json, sys
from dotenv import load_dotenv

from datetime import date, timedelta

from rich import print
from rich.console import Console
from rich.table import Table

import argparse

import sqlite3

load_dotenv()
API_KEY = os.getenv("USDA_API_KEY") #The API KEY is hidden due to privacy

today = date.today().isoformat()

parser = argparse.ArgumentParser(prog="CLI FITNESS TRACKER", description="Track Your Calories")
parser.add_argument("--show", "-s", help="Show history for a specific period (either day, week, or month)", choices=["day","week", "month", "profile"])
parser.add_argument("--create", action="store_true", help="Create the User Profile")
parser.add_argument("--update", action="store_true", help="Update the User Profile")
parser.add_argument("--age", help="Update the user age (8-120)", type=int)
parser.add_argument("--weight", help="Update the user weight (20-300 kg)", type=float)
parser.add_argument("--height", help="Update the user height (100-250 cm)", type=float)
parser.add_argument("--gender", help="Update the user gender", choices=["male", "female"])
parser.add_argument("--activity", help="Update the activity level ( 1 = Sedentary , 2 = Light , 3 = Moderate , 4 = Active , 5 = Very Active )", type=int)
parser.add_argument("--goal", help="Update the goal ( 1 = Gain Weight , 2 = Lose Weight , 3 = Maintain Weight)", type=int)
parser.add_argument("--clear", action="store_true", help="Clear the logs data")
parser.add_argument("--all", action="store_true", help="Clear the whole data, including profile")
args = parser.parse_args()

connector = sqlite3.connect("fitness_tracker.db")
cursor = connector.cursor()

console = Console(color_system="auto")


class Person:
    """
    Constructs an object for person by calling Person()
    The Object takes input from the user for age, weight, height, gender.
    """
    def __init__(self):
        #Get age
        while True:
            try:
                self._age: int = int(console.input("[bold blue]Enter your age (in years): ").strip())
                if  not (self._age>=8 and self._age<=120):
                    raise ValueError
            except ValueError:
                print("[red]Invalid age")
            else:
                break


        #Get weight
        while True:
            try:
                self._weight: float = float(console.input("[bold blue]Enter your weight (in kg): ").strip())
                if  not (self._weight>=20 and self._weight<=300):
                    raise ValueError
            except ValueError:
                print("[red]Invalid weight")
            else:
                break


        #Get height
        while True:
            try:
                self._height: float = float(console.input("[bold blue]Enter your height (in cm): ").strip())
                if  not (self._height>=100 and self._height<=250):
                    raise ValueError
            except ValueError:
                print("[red]Invalid height")
            else:
                break


        #Get gender
        while True:
            try:
                self._gender: str = console.input("[bold blue]Enter your gender (male/female): ").strip().lower()
                if self._gender not in ["male", "female"]:
                    raise ValueError
            except ValueError:
                print("[red]Invalid gender")
            else:
                break


        #Get activity level
        while True:
            try:
                self._activity: int = int(console.input("[bold blue]Choose your activity level: \n"
                "1. Sedentary (little/no exercise) \n"
                "2. Light (1-3 days/week) \n"
                "3. Moderate (3-5 days/week) \n"
                "4. Active (6-7 days/week) \n"
                "5. Very Active (Physical Job) \n").strip())

                if self._activity not in (1,2,3,4,5):
                    raise ValueError
            except ValueError:
                print("[red]Invalid input. Choose one option (1, 2, 3, 4 or 5)")
            else:
                break


        #Get goal
        while True:
            try:
                self._goal: int = int(console.input("[bold blue]Choose Your Goal: \n"
                "1. Gain weight \n"
                "2. Lose weight \n"
                "3. Maintain weight \n")
                )
                if self._goal not in (1, 2, 3):
                    raise ValueError
            except ValueError:
                print("[red]Invalid input. Choose one option (1, 2 or 3)")
            else:
                break



    @property
    def age(self) -> int:
        """
        Returns age
        :return: age of the person
        :rtype: int
        """
        return self._age


    @property
    def weight(self) -> float:
        """
        Returns weight
        :return: weight of the person
        :rtype: float
        """
        return self._weight


    @property
    def height(self) -> float:
        """
        Returns height
        :return: height of the person
        :rtype: float
        """
        return self._height


    @property
    def gender(self) -> str:
        """
        Returns gender
        :return: gender of the person
        :rtype: str
        """
        return self._gender

    @property
    def goal(self) -> int:
        """
        Returns the goal option of the person
        :return: either 1,2 or 3
        :rtype: int
        """
        return self._goal


    @property
    def activity(self) -> int:
        """
        Return the activity level of the person
        :return: either 1, 2, 3, 4, or 5
        :rtype: int
        """
        return self._activity




def main():

    activities: dict = {}
    load_activities(activities)

    #Load Profile
    create_profile()
    if args.create:
        result = cursor.execute("SELECT * FROM profile")
        row = result.fetchone()
        if not row:
            #Construct a Person object and get age, weight, height, gender, activity_level, and goal from the object
            person = Person()
            age: int = person.age
            weight: float = person.weight
            height: float = person.height
            gender: str = person.gender
            activity_level: int = person.activity
            goal: int = person.goal

            #INSERT USER INFO INTO THE PROFILE TABLE
            cursor.execute("""
                INSERT INTO profile(age, weight, height, gender, activity_level, goal)
                VALUES(?, ?, ?, ?, ?, ?)
            """, (age, weight, height, gender, activity_level, goal))

            connector.commit()
            connector.close()
            print("[green]USER PROFILE CREATED SUCCESSFULLY")
            sys.exit()

        print("[yellow]Profile already exists. Use --update to update the profile")
        sys.exit()

    #Create Tables
    create_food_logs_table()
    create_activity_logs_table()

    #SHOW HISTORY
    if args.show is not None:
        if args.show == "profile":
            result = cursor.execute("SELECT age, weight, height, gender, activity_level, goal FROM profile")
            row = result.fetchone()
            if row:
                alevels = {1: "Sedentary", 2: "Light", 3: "Moderate", 4: "Active", 5: "Very Active"}
                goals = {1: "Gain Weight", 2: "Lose Weight", 3: "Maintain Weight"}
                age, weight, height, gender, alevel, goal = row
                print(f"[purple]Age: [yellow]{age}")
                print(f"[purple]Weight: [yellow]{weight}")
                print(f"[purple]Height: [yellow]{height}")
                print(f"[purple]Gender: [yellow]{gender}")
                print(f"[purple]Activity Level: [yellow]{alevels[alevel]}")
                print(f"[purple]Goal: [yellow]{goals[goal]}")

                connector.close()
            else:
                print("[red]PROFILE NOT CREATED. RUN: 'python filename --create' to create profile.")
                sys.exit()

        else:
            start_date = get_date(args.show)
            console.rule(f"[bold cyan]FOOD SUMMARY ({args.show.upper()})")

            #Create Food Table using rich
            food_table = Table(title="FOOD LOG", show_lines=True)
            food_table.add_column("Date", justify="left", style="cyan")
            food_table.add_column("Calories Gained (KCAL)", justify="right", style="yellow")

            result = connector.execute("""SELECT date, SUM(calories)
                                FROM food_logs WHERE date>=?
                                GROUP BY date
                                ORDER BY date
            """, (start_date, ))

            #Get rows from the food_logs table
            rows = result.fetchall()
            for row in rows:
                date, calories_gained = row
                food_table.add_row(date, str(calories_gained))

            #Display Food Log Table
            if rows:
                console.print(food_table)
            else:
                print("[magenta]NO DATA FOUND")

            console.rule(f"[bold cyan]ACTIVITIES SUMMARY ({args.show.upper()})")

            #Create Activity Table using rich
            activity_table = Table(title="ACTIVITY LOG", show_lines=True)
            activity_table.add_column("Date", justify="left", style="cyan")
            activity_table.add_column("Calories Burned (KCAL)", justify="right", style="yellow")

            result = connector.execute("""SELECT date, SUM(calories)
                                FROM activity_logs WHERE date>=?
                                GROUP BY date
                                ORDER BY date
            """, (start_date, ))

            #Get rows from the activity table
            rows = result.fetchall()
            for row in rows:
                date, calories_burned = row
                activity_table.add_row(date, str(calories_burned))

            #Display Activity Log Table
            if rows:
                console.print(activity_table)
            else:
                print("[magenta]NO DATA FOUND")

            connector.close()

        sys.exit()


    #UPDATE PROFILE
    if args.update:
        result = cursor.execute("SELECT * FROM profile")
        row = result.fetchone()
        columns = {}
        if not row:
            print("[red]PROFILE DOES NOT EXIST. RUN: 'python filename --create' to create profile")
            sys.exit()
        if args.age is None and args.weight is None and args.height is None and args.gender is None and args.activity is None and args.goal is None:
            print("[red]:usage: python filename --update field_to_update value")
            sys.exit()
        if args.age is not None:
            if args.age>=8 and args.age<=120:
                columns["age"] = args.age
            else:
                print("[red]INVALID AGE RANGE")
                sys.exit()
        if args.weight is not None:
            if args.weight>=20 and args.weight<=300:
                columns["weight"] = args.weight
            else:
                print("[red]INVALID WEIGHT RANGE")
                sys.exit()
        if args.height is not None:
            if args.height>=100 and args.height<=250:
                columns["height"] = args.height
            else:
                print("[red]INVALID HEIGHT RANGE")
                sys.exit()
        if args.gender is not None:
            if args.gender in ("male", "female"):
                columns["gender"] = args.gender
            else:
                print("[red]INVALID GENDER RANGE")
                sys.exit()
        if args.activity is not None:
            if args.activity>=1 and args.activity<=5:
                columns["activity_level"] = args.activity
            else:
                print("[red]INVALID ACTIVITY LEVEL")
                sys.exit()
        if args.goal is not None:
            if args.goal>=1 and args.goal<=3:
                columns["goal"] = args.goal
            else:
                print("[red]INVALID GOAL")
                sys.exit()

        for col in columns.keys():
            cursor.execute(f"UPDATE profile SET {col}=?", (columns[col], ))

        connector.commit()
        connector.close()
        print("[green]PROFILE UPDATED SUCCESSFULLY")
        sys.exit()


    #CLEAR DATA
    if args.clear:
        if args.all:
            res = cursor.execute("SELECT * FROM profile").fetchone()
            if res is None:
                print("[red]PROFILE DOES NOT EXIST. RUN: 'python filename --create' to create a profile")
                sys.exit()
            warning = console.input("[bold red]WARNING: Are you sure you want to delete the entire data? (y/n): ").strip().lower()
            if warning in ("no", "n"):
                sys.exit()

            #CLEAR PROFILE
            cursor.execute("DELETE FROM profile")
        else:
            warning = console.input("[bold red]WARNING: Are you sure you want to delete all logs? (y/n): ").strip().lower()
            if warning in ("no", "n"):
                sys.exit()

        #CLEAR LOGS
        cursor.execute("DELETE FROM food_logs")
        cursor.execute("DELETE FROM activity_logs")

        connector.commit()
        print("[green]DATA CLEARED SUCCESSFULLY")
        sys.exit()

    result = cursor.execute("SELECT * FROM profile LIMIT 1")
    row = result.fetchone()

    if row:
        age, weight, height, gender, activity_level, goal = row[1:]
        print("[green]USER PROFILE LOADED")
    else:
        print("[red]PROFILE NOT CREATED. RUN: 'python filename --create' to create profile.")
        sys.exit()


    input_foods: list = get_input_foods()
    input_activities: list = get_input_activities(activities)
    total_calories_gained: float = 0
    total_calories_burned: float = 0


    #INSERT LOG DATA INTO THE TABLES
    insert_food_data(input_foods)
    insert_activity_data(input_activities, weight)


    #Summary of the Data Entered
    console.rule("[bold red]Today's Data Summary")
    display_food_summary(input_foods)
    display_activity_summary(input_activities, weight)

    #Calculate Total Calories Gained
    for food_data in input_foods:
        total_calories_gained += food_data["calories_per_g"]*food_data["quantity"]

    #Calculate Total Calories Burned
    for activity_data in input_activities:
        total_calories_burned += weight*activity_data["met_value"]*activity_data["duration"]



    BMR: float = calculate_bmr(age, weight, height, gender)
    TDEE: float = calculate_tdee(BMR, activity_level)
    calorie_balance: float = calculate_cb(total_calories_gained, TDEE)
    status: str = get_status(calorie_balance)
    bmi_value, bmi_category = calculate_bmi(height, weight)


    console.rule("[bold red]Your Stats")
    print(f"\n[green]-Your Body Mass Index (BMI) is [yellow]{bmi_value}[/yellow] which is categorized as {bmi_category}")
    print(f"-[green]Your BMR (calories burned at rest) is [yellow]{BMR:0.1f}[/yellow] kcal/day.")
    print(f"-[green]Calories gained today: [yellow]{total_calories_gained:0.1f}[/yellow] kcal")
    print(f"-[green]Calories burned today: [yellow]{total_calories_burned:0.1f}[/yellow] kcal")
    print(f"-[green]Approximate Maintenance Calories: [yellow]{TDEE:0.1f}[/yellow] kcal/day")
    print(f"-[green]You are in a [yellow]{status}[/yellow]")

    console.rule("[bold red]Recommendations")
    if goal == 1:
        if status == "Calorie Surplus":
            print("[green]-You are on the right track. Maintain this calorie intake consistently to gain weight.")
        elif status == "Calorie Deficit":
            print("[red]-Your calorie intake is less than your need today. You should slowly increase your calorie intake to gain weight.")
        else:
            print("[magenta]-You are neither losing weight nor gaining. You should slightly increase your calorie intake.")

        print(f"[bold magenta]-Approximate Target Daily Calories: [yellow]{TDEE + 350:0.1f}[/yellow] kcal")

    elif goal == 2:
        if status == "Calorie Deficit":
            print("[green]-You are on the right track. Maintain this calorie intake consistently to lose weight.")
        elif status == "Calorie Surplus":
            print("[red]-Your calorie intake is higher than your need today. You should slowly decrease your calorie intake to lose weight.")
        else:
            print("[magenta]-You are neither losing weight nor gaining. You should slightly decrease your calorie intake.")

        print(f"[bold magenta]-Approximate Target Daily Calories: [yellow]{TDEE - 350:0.1f}[/yellow] kcal")

    else:
        if status == "Maintenance mode":
            print("[green]-You are on the right track. Maintain this calorie intake consistently to maintain weight.")
        elif status == "Calorie Deficit":
            print("[red]-Your calorie intake is less. You should slightly increase your calorie intake to maintain weight.")
        else:
            print("[magenta]-Your calorie intake is higher. You should slightly decrease your calorie intake to maintain weight.")

        print(f"[bold magenta]-Approximate Target Daily Calories: [yellow]{TDEE:0.1f}[/yellow] kcal")


    if goal == 1 and (bmi_category.lower() in ("overweight", "obese")):
        print(
            "\n[bold red]NOTE: "
            f"Your BMI indicates you are {bmi_category}. "
            "Gaining weight may be dangerous for your health. Consider consulting a doctor or a professional.[/bold red]"
            )
    elif goal == 2 and (bmi_category.lower() == "underweight"):
        print(
            "\n[bold red]Note: Your BMI indicates you are underweight. "
            "Losing weight may be dangerous for your health. "
            "Consider consulting a doctor or a professional.[/bold red]"
            )
    print("[bold purple]###    This is only an approximation for a project. Not for medical use!!!    ###")

    connector.close()


#Get Date
def get_date(period):
    if period == "day":
        return date.today().isoformat()
    elif period == "week":
        return (date.today()-timedelta(days=7)).isoformat()
    else:
        return (date.today()-timedelta(days=30)).isoformat()

#Load activities data from the activities.csv file
def load_activities(where_to_load: dict):
    """
    Loads the activity names, intensity level, and MET value from a CSV file into a dictionary
    Takes One Positional Argument "where_to_load"
    :param where_to_load: the dictionary in which the data is to be loaded
    :where_to_load type: dict
    Does Not Return Anything, Just loads the CSV data from a file into the dictionary.
    """
    activities: dict = where_to_load
    #Get MET value for activities from a file
    with open("activities.csv") as activities_file:
        reader: dict = csv.DictReader(activities_file)
        for row in reader:
            if row["activity"] not in activities:
                activities[row["activity"]] = {}
            activities[row["activity"]][row["intensity"]] = float(row["met_value"])

#Create User Profile Table
def create_profile():
    """
    Creates the profile table in the database "fitness_tracker.db" for the CLI fitness tracker
    Takes No Positional Arguments
    Does Not Return Anything, Just creates the profile table (if it does not exist).
    """
    #CREATE A DATABASE TABLE FOR USER PROFILE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS "profile"(
            "id" INTEGER,
            "age" INTEGER NOT NULL,
            "weight" REAL NOT NULL CHECK("weight" >= 20 AND "weight" <= 300),
            "height" REAL NOT NULL CHECK("height" >= 100 AND "height" <= 250),
            "gender" TEXT NOT NULL CHECK("gender" in ("male", "female")),
            "activity_level" INTEGER NOT NULL,
            "goal" INTEGER NOT NULL,
            PRIMARY KEY("id")
        )
    """)

    connector.commit()


#Create Food Logs Table
def create_food_logs_table():
    """
    Creates a food_logs table in the "fitness_tracker.db" if it does not exist.
    Takes No Positional Arguments
    Does Not Return Anything
    """
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS food_logs(
            id INTEGER,
            date NUMERIC NOT NULL,
            name TEXT NOT NULL,
            quantity REAL NOT NULL CHECK(quantity>0),
            calories REAL CHECK(calories>=0),
            PRIMARY KEY(id)
        )
    """)

    connector.commit()


#Create Activity Logs Table
def create_activity_logs_table():
    """
    Creates "activity_logs" table in the "fitness_tracker.db", if it does not exist.
    Takes No Positional Arguments
    Does Not Return Anything
    """
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS activity_logs(
            id INTEGER,
            date NUMERIC NOT NULL,
            name TEXT NOT NULL,
            duration REAL NOT NULL CHECK(duration > 0),
            met REAL NOT NULL CHECK(met>0),
            calories REAL CHECK(calories>=0),
            PRIMARY KEY(id)
        )
    """)

    connector.commit()


#INSERT THE FOOD DATA INTO FOOD LOGS TABLE
def insert_food_data(input_foods_list: list):
    """
    Inserts the data fromt the "input_foods_list" into the "food_logs" table
    Takes One Positional Argument
    :param input_foods_list: The list that contains the input food data
    :input_foods_list type: list
    """
    for fdata in input_foods_list:
        fname, fquantity = fdata["food"], fdata["quantity"]
        fcalories = fdata["quantity"]*fdata["calories_per_g"]
        cursor.execute("""INSERT INTO food_logs (date, name, quantity, calories)
        VALUES(?, ?, ?, ?)
        """, (today, fname, fquantity, fcalories))

    connector.commit()


#INSERT THE ACTIVITY DATA INTO ACTIVITY LOGS TABLE
def insert_activity_data(input_activities_list: list, weight: float):
    """
    Inserts the data from the "input_activities_list" into the "activity_logs" table
    Takes Two Positional Arguments
    :param input_activities_list: The list that contains the input activity data
    :input_activities_list type: list
    :param weight: the weight of the user in kg
    :weight type: float
    """
    for adata in input_activities_list:
        aname, aduration, amet = adata["activity"], adata["duration"], adata["met_value"]
        acalories = weight*adata["duration"]*adata["met_value"]
        cursor.execute("""INSERT INTO activity_logs (date, name, duration, met, calories)
        VALUES(?, ?, ?, ?, ?)
        """, (today, aname, aduration, amet, acalories))

    connector.commit()



#Search for Food
def search_food(query: str) -> None|list:
    """
    Fetches the food(query) data from the USDA API
    Takes one non-optional argument query.
    :param query: the food to search data for
    :query type: str
    :return: all the data matched with query stored in a dictionary as key-value pairs which is stored in a list. Returns None if there is an error
    :rtype: Either None or list
    """
    query = query.strip().lower()

    cache = load_cache()
    if query in cache:
        return cache[query]

    try:
        response = requests.get("https://api.nal.usda.gov/fdc/v1/foods/search?", params = {"api_key": API_KEY, "query": query})
        response.raise_for_status()
    except (requests.HTTPError, json.JSONDecodeError, requests.exceptions.RequestException):
        return None

    content = response.json()
    results = []
    for data in content["foods"]:
        fdc = data["fdcId"]
        food = data["description"]
        calories = None
        for nutrient in data["foodNutrients"]:
            if nutrient["nutrientId"] == 1008:
                calories = nutrient["value"]
                break

        results.append({"foodName": food, "fdcId": fdc, "calories": calories})

    cache[query] = results
    save_cache(cache)
    return results

#Load Cache into a JSON file
def load_cache():
    """
    Loads the data into a json file from 'food_cache.json' file to store as a cache in the program
    Takes 0 arguments
    :return: Returns the cache dict loaded from the file 'food_cache.json' or returns an empty dict if there is an error
    :rtype: dict
    """
    try:
        with open("food_cache.json") as cache_file:
            cache_dict = json.load(cache_file)
            return cache_dict
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


#Save Cache form a JSON file
def save_cache(cache_dict: dict):
    """
    Saves the cache from a dictionary into a json file 'food_cache.json'
    Takes 1 non-optional argument
    :param cache_dict: the dictionary to store as a json file
    :cache_dict type: dict
    """
    with open("food_cache.json", "w") as json_file:
        json.dump(cache_dict, json_file, indent=2 )


#Get Input Foods
def get_input_foods() -> list:
    """
    Gets the food input from the user. Gets the food eaten and quantity
    Handles Errors Properly and Offers Some Flexibility for User Input
    Calculates the calories-per-gram using the USDA Database
    :returns: Returns a list containing dictionaries that contain food information (food name, quantity of the food, calories-per-gram)
    :rtype: list
    """
    input_foods: list = []
    while True:
        try:
            food = console.input("[bold blue]Enter a food ('quit' to exit): ").strip().lower()
            if not food:
                print("[red]Invalid input")
                continue
            if food in ("q", "quit", "exit"):
                break
            matched_foods = search_food(food)
            if matched_foods is None:
                print("[red]Unable to Access the Food Database. Check Your Internet Connection and Try Again.")
                continue
            if not matched_foods:
                print(f"[red]Food Not Found. Try a different name.")
                continue

            display_count = min(10, len(matched_foods))
            print(f"[bold magenta]Top {display_count} matches for {food}: ")
            while True:
                for i, item in enumerate(matched_foods[:display_count], start=1):
                    if item['calories'] is None:
                        calories = '[red]Calories Unavailable[/red]'
                    else:
                        calories = f"[magenta][yellow]{item['calories']}[/yellow] kcal/100g"

                    print(f"[magenta][yellow]{i}.[/yellow] {item['foodName']} ({calories})")

                choice = console.input("[bold blue]Choose a number (or 'none'): ").strip()

                if choice.lower()  == "none":
                    raise ValueError
                elif choice.isdigit():
                    index = int(choice)
                    if 1<=index<=display_count:
                        choice = matched_foods[index-1]
                        food_name = choice["foodName"]
                        calories_per_100g = choice["calories"]
                        if calories_per_100g is None:
                            print(f"[red]Unable to get the calories for {food_name}. Try a different name.")
                            continue
                        break
                    else:
                        print(f"[red]Invalid number. Please enter a number from 1-{display_count}")
                        continue
                else:
                    print("[red]Invalid input. Please enter a number (or 'none').")
                    continue

            while True:
                try:
                    quantity = float(console.input(f"[bold blue]Enter the quantity consumed for {food_name} (in grams): ").strip())
                    if not quantity or quantity<=0:
                        raise ValueError
                    break
                except ValueError:
                    print("[red]Invalid Quantity")
                    continue

            input_foods.append({"food": food_name, "calories_per_g": calories_per_100g/100, "quantity": quantity})
        except ValueError:
            continue

    return input_foods


#Get Input Activities
def get_input_activities(activities_data: dict) -> list:
    """
    Gets the activity input from the user. Gets the activity performed, duration and intensity level
    Handles Errors Properly and Offers Some Flexibility for User Input
    Calculates the calories-per-gram using the "activities.csv" file
    :param activities_data: A list containing the activities data (dictionaries containing activity and their met values along with intensity)
    :activities_data type: list
    :returns: Returns a list containing dictionaries that contain activity information (activity name, duration of the activity, MET value of the activity)
    :rtype: list
    """
    input_activities: list = []
    while True:
        try:
            activity = console.input("[bold blue]Enter an activity ('quit' to exit): ").strip().lower()
            if not activity:
                print("[red]Invalid input")
                continue

            if activity in ("q" ,"quit", "exit"):
                break

            if  not activity in activities_data:
                activity_suggestions = get_suggestions(activity, activities_data.keys())
                if activity_suggestions is  None:
                    print("[red]Activity Not Found")
                    continue

                elif len(activity_suggestions) == 1:
                    choice = console.input(f"[bold blue]Did you mean {activity_suggestions[0]}? (yes/no)").strip().lower()
                    if choice == "yes":
                        activity = activity_suggestions[0]
                    else:
                        continue
                else:
                    while True:
                        print("[bold cyan]This activity does not exist. Did you mean one of these? ")
                        for i, sugg in enumerate(activity_suggestions, start=1):
                            print(f"[cyan][yellow]{i}.[/yellow] {sugg}")
                        choice = console.input("[bold blue]Enter a number (or Type 'None'): ").strip().lower()
                        if choice == "none":
                            raise ValueError

                        if choice.isdigit():
                            index = int(choice)
                            if 1<=index<=len(activity_suggestions):
                                activity = activity_suggestions[index-1]
                                break
                            else:
                                print(f"[red]Invalid number. Please enter a number from 1-{len(activity_suggestions)}")
                                continue
                        else:
                            print("[red]Invalid input")
                            continue

            intensity_map = list(activities_data[activity].keys())
            if len(intensity_map) == 1:
                print(f"[cyan]This activity only has {intensity_map[0]} Intensity.")
                intensity = intensity_map[0]
            else:
                while True:
                    print(f"[bold cyan]Available Intensity Levels for {activity}:")
                    for i , level in enumerate(intensity_map, start=1):
                        print(f"[cyan][yellow]{i}.[/yellow] {level}")

                    choice = console.input("[bold blue]Choose an Intensity Level by number: ").strip()
                    if choice.isdigit():
                        index = int(choice)
                        if 1<=index<=len(intensity_map):
                            intensity = intensity_map[index-1]
                            break
                        else:
                            print(f"[red]Please enter a number between 1 and {len(intensity_map)}")
                            continue
                    else:
                        print("[red]Invalid input. Please enter a number.")
                        continue

            met_value = activities_data[activity][intensity]

            while True:
                try:
                    duration = float(console.input("[bold blue]Enter the Duration of the Activity (in hours): ").strip())
                    if not (duration>0 and duration<=24):
                        raise ValueError
                    break
                except ValueError:
                    print("[red]Invalid Duration. Please enter a number between 0 and 24.")
                    continue

            input_activities.append({"activity": activity, "met_value": met_value, "duration": duration})
        except ValueError:
            continue

    return input_activities


#DISPLAY FOOD SUMMARY
def display_food_summary(foods_list: list):
    """
    Displays the Input Food Data Summary from a list "foods_list"
    Takes One Postional Argument
    :param foods_list: the list which contains the food data in dictionaries
    :foods_list type: list
    """
    if foods_list:
        print("[bold cyan]Foods Eaten: ")
        for item in foods_list:
            calories_gained = item["calories_per_g"] * item["quantity"]
            calories_gained = round(calories_gained, 2)
            print(f"[green][yellow]{item['quantity']}[/yellow] grams of {item['food']}: [yellow]{calories_gained}[/yellow] kcal")
    else:
        print("[magenta]No Foods Recorded.")


#DISPLAY ACTIVITY SUMMARY
def display_activity_summary(activities_list: list, weight: float):
    """
    Displays the Input Activity Data Summary from a list "activities_list"
    Takes Two Postional Arguments
    :param activities_list: the list which contains the activity data in dictionaries
    :activities_list type: list
    :param weight: the weight of the user in kg
    :weight type: float
        """
    if activities_list:
        print("[bold cyan]Activities Performed: ")
        for item in activities_list:
            calories_burned = weight*item['met_value']*item['duration']
            calories_burned = round(calories_burned, 2)
            print(f"[green][yellow]{item['activity']}[/yellow] for {item['duration']} hours: [yellow]{calories_burned}[/yellow] kcal")
    else:
        print("[magenta]No Activities Recorded.")

#Calculate BMR
def calculate_bmr(age: int, weight: float, height: float, gender: str) -> float:
    """
    Calculates BMR (Basal Metabolic Rate)
    Takes four non-optional arguments age, weight, height, and gender.
    :param age: age
    :age type: int
    :param weight: weight
    :weight type: float
    :param height: height
    :height type: float
    :param gender: gender
    :gender type: str
    :return: the calculated BMR based on age
    :rtype: float
    """
    if gender == "male":
        return (10*weight)+(6.25*height)-(5* age) + 5
    elif gender == "female":
        return (10*weight)+(6.25*height)-(5*age)-161



#Calculate Calorie Balance
def calculate_cb(fcal: float, mcal: float) -> float:
    """
    Calculates Calorie Balance
    Takes two non-optional arguments calories from food and maintenance calories.
    :param fcal: food calories
    :fcal type: float
    :param mcal: maintenance calories
    :mcal type: float
    :return: calorie balance
    :rtype: floa
    """
    return fcal - mcal


#Get Status
def get_status(cb: float) -> str:
    """
    Takes Calorie Balance as an argument and returns whether it is Calorie Surplus or Calorie Deficit or Maintained
    Takes one non-optional argument
    :param cb: calorie balance
    :cb type: float
    :return:
    "Calorie Surplus" if cb>200
    "Calorie Deficit" if cb<-200
    "Maintained" if in between -200 and 200
    :rtype: str
    """
    if cb>200:
        return "Calorie Surplus"
    elif cb<-200:
        return "Calorie Deficit"
    else:
        return "Maintenance mode"


#Calculte TDEE (Total Daily Energy Expenditure)
def calculate_tdee(bmr: float, alevel: int) -> float:
    """
    Calculates TDEE (Total Daily Energy Expenditure)
    :param bmr: base metablic rate
    :bmr type: float
    :param alevel: the level of the activity, either 1, 2, 3, 4, or 5
    :activity_level type: int
    :return: TDEE
    :rtype: float
    """
    if alevel == 1:
        return bmr * 1.2
    elif alevel == 2:
        return bmr * 1.375
    elif alevel == 3:
        return bmr * 1.55
    elif alevel == 4:
        return bmr * 1.725
    else:
        return bmr * 1.9


def calculate_bmi(height: float, weight: float) -> tuple:
    """
    Calculates BMI (Body Mass Index) by using two non-optional parameters height and weight.
    :param height: Height in centimeters
    :height type: float
    :param weight: Weight in kilograms
    :weight type: float
    :return: returns the calculated bmi and the category it falls in.
    :rtype: tuple -> (float, str)
    """
    height = height/100
    bmi = weight/(height**2)
    bmi = round(bmi,  1)

    if bmi< 18.5:
        category = "Underweight"
    elif bmi>=18.5 and bmi<25:
        category = "Healthy"
    elif bmi>=25.0 and bmi<30:
        category = "Overweight"
    else:
        category = "Obese"

    return bmi, category


def get_suggestions(user_input: str, options: list|tuple) -> list|None:
    """
    Returns the closest matches to the user input from a list.
    :param user_input: the word to match
    :param type: str
    :param options: options of words
    :options type: list or a tuple
    :return: returns None if no close matches found otherwise returns a list of matches
    :rtype: either None or list
    """
    suggestions = difflib.get_close_matches(user_input, options, cutoff = 0.6)
    if len(suggestions) == 0:
        return None

    return suggestions


if __name__ == "__main__":
    main()


