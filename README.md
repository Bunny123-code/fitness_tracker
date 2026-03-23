# CLI Fitness Tracker

A Simple Command Line Interface Fitness Tracker, that helps you create a profile, log foods and activities into the database, calculate the necessary calculations for you using your data and also shows some recommendations and tracks history as well.


- Uses Official USDA Food Database to get accurate data. For activities, the data is taken from reliable sources and stored in a .csv file.

- Calculations are done using official formulas.

### Features:

- Create a Profile that includes age, weight, height, gender, activity level and goal.

- Update the profile anytime.

- Save your daily logs in a database.

- View your daily, weekly, or monthly progress anytime.

- Clear all logs anytime.

- Or clear the entire data (logs + profile) anytime.

### Requirements:

1. The user must have Python 3.8+ installed

2. The libraries given in the 'requirements.txt' must be installed.

You can install these libraries using the command:

```bash

pip install -r requirements.txt

```

3. The user must have his own USDA API Key (as we can't show our API key publically)

Link to get the API Key: https://fdc.nal.usda.gov/api-key-signup (Signing up does not take much time)

Or you can optionally use a 'DEMO_KEY' instead of signing up for your own API Key.

API Setup:

Create a file named exactly '.env' and add your API Key just like this:

```plaintext

USDA_API_KEY=your_api_key_here

```

If you want to use DEMO Key you should write exactly this:

```plaintext

USDA_API_KEY="DEMO_KEY"

```

That's it.


### How To Run Program?

1. To Create a Profile, Run:

```bash

python filename --create

```

in your terminal.

For example:

'python fitness-tracker.py --create' will prompt you for your age, weight, height, gender, activity level and goal.

2. To update anything in the profile, Run:

```bash

python filename --update (fields to update)

```

For example:

'python fitness-tracker.py --update --age 25 --weight 68' will update the age to 25 years and weight to 68 kg.

3. To input foods, activities, track your calories and get recommendations, run the program normally:

```bash

python filename

```

For example:

When you run 'python fitness-tracker.py',
The program will prompt you for food eaten and the quantity in a loop until you input 'q' or 'quit' or 'exit' to exit the loop.
Then it would prompt for the activity name, intensity of the activity, and the duration the activity was performed in a loop until you type 'q' or 'quit' or 'exit'.

Then it would calculate the results and give output and recommendations.

4. To delete the data, Run:

```bash

python filename --clear [--all]

```

For example:

'python fitness-tracker.py --clear' would clear the food and activities inputs (logs) only.
But 'python fitness-tracker.py --clear --all' would clear the logs and the profile data.



### File Structure:

fitness-tracker/
    fitness-tracker.py (Main Program)
    activities.csv
    requirements.txt
    README.md
    .env.example (Example .env file)
    .gitignore

#### NOTE: This is just  a project for educational purposes, It MUST NOT be used as a medical advice.



# I Learned:

- How to use API effectively.

- How to use classes effectively.

- The 'rich' library.

- How to use 'argparse' library effectively.

- That we should start slow and  improve ourselves.


This is my first project.


### NEXT IMPROVEMENTS:

We can scale this program more, by adding GUI or using Flask or Django to make it a web-application.


# PERSONAL NOTE:

This is just a simple Beginner Level Calorie Tracker, I just completed the 'CS50's Introduction to Programming with Python' course and decided to make this program.

Then to make more improvements, I also took the 'CS50's Introduction Databases Using SQL' course.

I learned many things along the way. I always try to improve myself. I have improved myself and learned many things. There were many things that I did not know and was confused at the beginning but I learned as I started.
