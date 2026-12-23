"""Part C: Academic Analytics."""

from a import find_student
from b import attendance_percentage
from common import ask_text, ask_number, show_records, choose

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


def academic_menu(students, attendance, results):
    choice = choose(["Record or update result", "Academic analytics", "Back"])
    if choice == "Record or update result":
        record_result(students, results)
    elif choice == "Academic analytics":
        academic_report(students, attendance, results)
