# Spring 2026 AI department study

Open Department.html in a browser. Use the semester and section selectors to compare time gaps, inspect moves, review overlaps and export CSV. The live editor is a separate synthetic demonstration. This is a study of the supplied timetable, not an operational replacement.

## Scope and assumptions
The extracted AI worksheet contained 39 regular section blocks across eight semesters. Each semester and section is a distinct cohort. Repeated shared courses appear in each associated cohort. Group assignments for shared courses are inferred from row order. Folded lines in course titles were rejoined. Pre-medical bridge and technical elective listings are treated as resource reservations along with Data Science, not assigned to particular students. No additional enrollment assumptions were made.

The tab-separated snapshot has no header. Fields are group, code, course, listed section, instructor token, fallback room, then Monday through Saturday. Trailing blanks are omitted. The room written in a time cell takes precedence. Times use the daytime academic clock. Instructor names were matched after case, title and whitespace normalization. Similar names can refer to different people. TBA and blank resources cannot establish availability. Tokens are local to this study. Keep these records private pending clearance to publish.

## Algorithm
Run python department.py to regenerate Department.html and evidence/department.json. Run python -m unittest discover -s tests -v to check the package. No live workbook connection is needed. The department snapshot was prepared from extracted rows, not through the three-section XLSX utility.

470 timed cohort entries and 200 other reservations are modeled. 42 untimed cohort rows are flagged separately. Group waiting time equals the gaps in the union of each day's occupied intervals, including regular breaks. These are section totals, not student-hours. Split labs can be concurrent. Eight existing pairs share a group, known room or teacher during overlapping times. All are pinned for review, including three split-lab pairs. This deliberately preserves existing issues. Unlisted classes or unidentified faculty can conceal more.

224 entries with known resources, matching section labels, standard durations and no flagged overlaps may move. Day, room, instructor and duration stay unchanged. Only starts observed on the same weekday for that duration are considered. Greedy takes the earliest feasible start in source order. The optimizer enumerates joint choices for one section-day at a time, rejects overlaps and minimizes gap minutes, breaking ties with fewer changes. It stops after convergence or four passes. The result may be locally optimal only. Time between rooms, prayer breaks, optional courses, room capacity and faculty preferences require external verification.

## Results
Original 248 h, greedy 288 h 30 min, optimized 228 h 45 min. Sixteen shifts reduce gaps for 13 cohorts, with no increase for the remaining 26. The fourth-semester pilot uses a narrower set of reservations and a different search method. Use this study's own baseline for comparisons.
