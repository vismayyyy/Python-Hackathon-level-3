"""Part D: Reports and Data Management."""

import csv
import json
from b import attendance_percentage
from c import ranked_students
from common import choose

STUDENT_FILE = "students.csv"
ATTENDANCE_FILE = "attendance.json"
RESULT_FILE = "results.csv"
STUDENT_FIELDS = ["id", "name", "department", "year", "contact"]
RESULT_FIELDS = ["student_id", "subject", "marks"]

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


def write_report(students, attendance, results):
    rates = []
    for student in students:
        rate = attendance_percentage(attendance, student["id"])
        if rate is not None:
            rates.append(rate)
    average = sum(rates) / len(rates) if rates else 0
    with open("academic_report.txt", "w", encoding="utf-8") as file:
        file.write("Total students: " + str(len(students)) + "\n")
        file.write(f"Average attendance: {average:.2f}%\nTop performers:\n")
        for student in ranked_students(students, results)[:3]:
            file.write(str(student) + "\n")
        file.write("Below 75% attendance:\n")
        for student in students:
            rate = attendance_percentage(attendance, student["id"])
            if rate is not None and rate < 75:
                file.write(student["id"] + " " + student["name"] + f" {rate:.2f}%\n")
    print("academic_report.txt generated.")


def load_records():
    students = read_csv(STUDENT_FILE, STUDENT_FIELDS)
    attendance = read_json(ATTENDANCE_FILE, [])
    results = read_csv(RESULT_FILE, RESULT_FIELDS)
    return students, attendance, results


def save_records(students, attendance, results):
    write_csv(STUDENT_FILE, STUDENT_FIELDS, students)
    write_json(ATTENDANCE_FILE, attendance)
    write_csv(RESULT_FILE, RESULT_FIELDS, results)


def reports_menu(students, attendance, results):
    choice = choose(["Generate text report", "Save records", "Back"])
    if choice == "Generate text report":
        write_report(students, attendance, results)
    elif choice == "Save records":
        save_records(students, attendance, results)
        print("Records saved.")
