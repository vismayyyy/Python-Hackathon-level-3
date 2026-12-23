"""Part A: Student Management."""

from common import ask_text, ask_integer, show_records, choose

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


def student_menu(students, attendance, results):
    choice = choose(["Add student", "Display students", "Search students",
                     "Update student", "Delete student", "Department view", "Back"])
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
