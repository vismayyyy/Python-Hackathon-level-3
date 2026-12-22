import csv
import json
import re


def read_json(filename, default):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return default


def write_json(filename, data):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def read_csv(filename, fields):
    records = []
    try:
        with open(filename, "r", encoding="utf-8", newline="") as file:
            reader = csv.reader(file)
            first = True
            for row in reader:
                if first:
                    if row != fields:
                        raise ValueError("Unexpected columns in " + filename)
                    first = False
                elif row:
                    if len(row) != len(fields):
                        raise ValueError("Invalid row in " + filename)
                    record = {}
                    for i in range(len(fields)):
                        record[fields[i]] = row[i]
                    records.append(record)
    except FileNotFoundError:
        return []
    return records


def write_csv(filename, fields, records):
    with open(filename, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(fields)
        for record in records:
            row = []
            for field in fields:
                row.append(record[field])
            writer.writerow(row)


def ask_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Please enter a value.")


def ask_number(prompt, minimum=0):
    while True:
        try:
            value = float(input(prompt))
            if value >= minimum:
                return value
        except ValueError:
            pass
        print("Enter a number greater than or equal to", minimum)


def ask_integer(prompt, minimum=1):
    while True:
        try:
            value = int(input(prompt))
            if value >= minimum:
                return value
        except ValueError:
            pass
        print("Enter a whole number greater than or equal to", minimum)


def valid_date(date):
    if not re.search(r"^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$", date):
        return False
    year = int(date[0:4])
    month = int(date[5:7])
    day = int(date[8:10])
    days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if year % 400 == 0 or (year % 4 == 0 and year % 100 != 0):
        days[1] = 29
    return year > 0 and day <= days[month - 1]


def ask_date(prompt="Date (YYYY-MM-DD): "):
    while True:
        date = input(prompt).strip()
        if valid_date(date):
            return date
        print("Enter a valid date as YYYY-MM-DD.")


def choose(options, prompt="Choice: "):
    while True:
        for i in range(len(options)):
            print(str(i + 1) + ".", options[i])
        choice = input(prompt).strip()
        for i in range(len(options)):
            if choice == str(i + 1):
                return options[i]
        print("Invalid choice.")


def show_records(records):
    if not records:
        print("No records found.")
    for record in records:
        print(record)

