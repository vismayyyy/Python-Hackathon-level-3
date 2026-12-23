from a import student_menu
from b import attendance_menu
from c import academic_menu
from d import load_records, save_records, reports_menu
from common import choose


def main():
    students, attendance, results = load_records()
    while True:
        choice = choose(["A. Student Management", "B. Attendance Management",
                         "C. Academic Analytics", "D. Reports and Data Management", "Exit"])
        if choice == "A. Student Management":
            student_menu(students, attendance, results)
        elif choice == "B. Attendance Management":
            attendance_menu(students, attendance)
        elif choice == "C. Academic Analytics":
            academic_menu(students, attendance, results)
        elif choice == "D. Reports and Data Management":
            reports_menu(students, attendance, results)
        elif choice == "Exit":
            save_records(students, attendance, results)
            print("Records saved. Goodbye.")
            break
        save_records(students, attendance, results)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, IOError) as error:
        print("Could not read or save data:", error)
