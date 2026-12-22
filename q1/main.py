from storage import *

STUDENT_FILE = "students.csv"
ATTENDANCE_FILE = "attendance.json"
RESULT_FILE = "results.csv"
STUDENT_FIELDS = ["id", "name", "department", "year", "contact"]
RESULT_FIELDS = ["student_id", "subject", "marks"]


def find_student(students, student_id):
    for student in students:
        if student["id"].lower() == student_id.lower():
            return student
    return None


def student_details():
    return {
        "name": ask_text("Name: "),
        "department": ask_text("Department: "),
        "year": str(ask_integer("Year: ")),
        "contact": ask_text("Contact number: ")
    }


def add_student(students):
    student_id = ask_text("Student ID: ")
    if find_student(students, student_id):
        print("Student ID already exists.")
        return
    student = student_details()
    student["id"] = student_id
    students.append(student)
    print("Student added.")


def search_students(students):
    query = ask_text("ID or name: ").lower()
    show_records(list(filter(lambda s: query in s["id"].lower()
                            or query in s["name"].lower(), students)))


def update_student(students):
    student = find_student(students, ask_text("Student ID: "))
    if student is None:
        print("Student not found.")
        return
    details = student_details()
    for field in details:
        student[field] = details[field]
    print("Student updated.")


def delete_student(students, attendance, results):
    student = find_student(students, ask_text("Student ID: "))
    if student is None:
        print("Student not found.")
        return
    if input("Delete student and related records? (yes/no): ").strip().lower() != "yes":
        return
    student_id = student["id"].lower()
    students.remove(student)
    attendance[:] = list(filter(lambda a: a["student_id"].lower() != student_id, attendance))
    results[:] = list(filter(lambda r: r["student_id"].lower() != student_id, results))
    print("Student and related records deleted.")


def department_view(students):
    department = ask_text("Department: ").lower()
    show_records(list(filter(lambda s: s["department"].lower() == department, students)))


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


def record_result(students, results):
    student = find_student(students, ask_text("Student ID: "))
    if student is None:
        print("Student not found.")
        return
    subject = ask_text("Subject: ")
    marks = ask_number("Marks out of 100: ")
    if marks > 100:
        print("Marks cannot exceed 100.")
        return
    for result in results:
        if result["student_id"].lower() == student["id"].lower() and result["subject"].lower() == subject.lower():
            result["marks"] = str(marks)
            print("Result updated.")
            return
    results.append({"student_id": student["id"], "subject": subject, "marks": str(marks)})
    print("Result recorded.")


def student_average(results, student_id):
    total = 0
    count = 0
    for result in results:
        if result["student_id"].lower() == student_id.lower():
            total += float(result["marks"])
            count += 1
    if count == 0:
        return None
    return total / count


def ranked_students(students, results):
    ranked = []
    for student in students:
        average = student_average(results, student["id"])
        if average is not None:
            ranked.append({"id": student["id"], "name": student["name"], "average": average})
    return sorted(ranked, key=lambda s: s["average"], reverse=True)


def subject_performance(results):
    subjects = set()
    for result in results:
        subjects.add(result["subject"].lower())
    for subject in sorted(subjects):
        total = 0
        count = 0
        for result in results:
            if result["subject"].lower() == subject:
                total += float(result["marks"])
                count += 1
        print(subject, f"Average: {total / count:.2f}")


def academic_report(students, attendance, results):
    ranked = ranked_students(students, results)
    print("Top 3 students:")
    show_records(ranked[:3])
    if ranked:
        total = 0
        for student in ranked:
            total += student["average"]
        print(f"Class average: {total / len(ranked):.2f}")
    print("Failed subjects (below 40):")
    show_records(list(filter(lambda r: float(r["marks"]) < 40, results)))
    print("Subject performance:")
    subject_performance(results)
    print("Low attendance and low performance (average below 40):")
    for student in students:
        attendance_rate = attendance_percentage(attendance, student["id"])
        average = student_average(results, student["id"])
        if attendance_rate is not None and average is not None and attendance_rate < 75 and average < 40:
            print(student["id"], student["name"])
    print("Department summaries:")
    departments = set()
    for student in students:
        departments.add(student["department"].lower())
    for department in sorted(departments):
        total = 0
        count = 0
        for student in students:
            if student["department"].lower() == department:
                average = student_average(results, student["id"])
                if average is not None:
                    total += average
                    count += 1
        if count:
            print(department, f"Average: {total / count:.2f}")
        else:
            print(department, "No results")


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


def main():
    students = read_csv(STUDENT_FILE, STUDENT_FIELDS)
    attendance = read_json(ATTENDANCE_FILE, [])
    results = read_csv(RESULT_FILE, RESULT_FIELDS)
    options = ["Add student", "Display students", "Search students", "Update student",
               "Delete student", "Department view", "Record attendance", "Attendance history",
               "Low attendance", "Record or update result", "Academic analytics",
               "Generate text report", "Exit"]
    while True:
        choice = choose(options)
        if choice == "Add student":
            add_student(students)
        elif choice == "Display students":
            show_records(students)
        elif choice == "Search students":
            search_students(students)
        elif choice == "Update student":
            update_student(students)
        elif choice == "Delete student":
            delete_student(students, attendance, results)
        elif choice == "Department view":
            department_view(students)
        elif choice == "Record attendance":
            record_attendance(students, attendance)
        elif choice == "Attendance history":
            attendance_history(students, attendance)
        elif choice == "Low attendance":
            low_attendance(students, attendance)
        elif choice == "Record or update result":
            record_result(students, results)
        elif choice == "Academic analytics":
            academic_report(students, attendance, results)
        elif choice == "Generate text report":
            write_report(students, attendance, results)
        write_csv(STUDENT_FILE, STUDENT_FIELDS, students)
        write_json(ATTENDANCE_FILE, attendance)
        write_csv(RESULT_FILE, RESULT_FIELDS, results)
        if choice == "Exit":
            break


if __name__ == "__main__":
    try:
        main()
    except (ValueError, IOError) as error:
        print("Could not read or save data:", error)

