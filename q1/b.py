"""Part B: Attendance Management."""

from a import find_student
from common import ask_text, ask_date, choose, show_records

def record_attendance(students, attendance):
    student = find_student(students, ask_text("Student ID: "))
    if student is None:
        print("Student not found.")
        return
    date = ask_date()
    for record in attendance:
        if record["student_id"].lower() == student["id"].lower() and record["date"] == date:
            print("Attendance already recorded for this date.")
            return
    status = choose(["Present", "Absent"], "Status: ")
    attendance.append({"student_id": student["id"], "date": date, "status": status})
    print("Attendance recorded.")


def attendance_percentage(attendance, student_id):
    total = 0
    present = 0
    for record in attendance:
        if record["student_id"].lower() == student_id.lower():
            total += 1
            if record["status"] == "Present":
                present += 1
    if total == 0:
        return None
    return present * 100 / total


def attendance_history(students, attendance):
    student = find_student(students, ask_text("Student ID: "))
    if student is None:
        print("Student not found.")
        return
    show_records(list(filter(lambda a: a["student_id"].lower() == student["id"].lower(), attendance)))
    percentage = attendance_percentage(attendance, student["id"])
    if percentage is not None:
        print(f"Attendance: {percentage:.2f}%")


def low_attendance(students, attendance):
    for student in students:
        percentage = attendance_percentage(attendance, student["id"])
        if percentage is not None and percentage < 75:
            print(student["id"], student["name"], f"{percentage:.2f}%")


def attendance_menu(students, attendance):
    choice = choose(["Record attendance", "Attendance history", "Low attendance", "Back"])
    if choice == "Record attendance":
        record_attendance(students, attendance)
    elif choice == "Attendance history":
        attendance_history(students, attendance)
    elif choice == "Low attendance":
        low_attendance(students, attendance)
