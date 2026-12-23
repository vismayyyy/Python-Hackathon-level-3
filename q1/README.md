# SmartCampus

From this folder run `python main.py`.

The main menu opens the four parts.

- `a.py` manages students.
- `b.py` records attendance and shows attendance history.
- `c.py` records marks and displays academic analytics.
- `d.py` loads and saves records and generates the text report.

`main.py` runs the menu. `common.py` contains shared input and display helpers.

Add students first, then record attendance and subject marks. Use Part D to generate the text report.

Data files: students.csv, attendance.json, results.csv and academic_report.txt.

Marks are out of 100. Marks below 40 are treated as a fail. Low attendance means below 75%. Students without attendance or marks are excluded from the corresponding averages. Class average is the mean of student averages.

