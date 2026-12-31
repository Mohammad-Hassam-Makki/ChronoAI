# V6.2 / Preview time fixes
Extract fully, run Start.bat and open a saved project. Preview time fixes searches same-room alternatives on the same or another day, including fixed meetings for explicit approval. Review changes and gap totals before applying. Unknown faculty and subgroup membership need manual verification. Save as a new project. Undo restores the previous schedule.

# ChronoAI V6.1 / Available rooms

Extract the entire ZIP and launch Start.bat. In the Schedule studio review queue, each affected meeting lists rooms available for its full time interval. Click Use next to a room to recheck its availability and move the meeting without changing its time. Undo reverses the move. Save project to keep it. Click the meeting itself for manual editing.

The room list uses the current project snapshot, including AI, DS, bridge and elective reservations, room limits and availability blocks. A booking ending at the requested start or starting at the requested end does not conflict. Known undersized rooms are removed. When both numbers are known, capacity matches come first, followed by prior use for the same course code and duration and then smaller rooms. Unknown capacity or enrollment is clearly labeled. Verify lab equipment and external bookings before adopting a move. A room change cannot solve a teacher or section collision. Room suggestions require no OR-Tools installation.

# ChronoAI V6 / Schedule studio

1. Extract the whole ZIP to a writable folder. Keep all files together.
2. With Python 3.10+ on PATH, double-click Start.bat. Keep the console open. The studio runs only on 127.0.0.1. If the browser does not launch, open the printed URL. Stop with Ctrl+C.
3. Optional for CP-SAT results: run Enable-Solver.bat once with internet, then restart Start.bat. This installs the pinned OR-Tools package and dependencies in the extracted packages directory. Check the engine label at the top. The local heuristic works without downloads. Tested with Windows x64 and Python 3.14.
4. Start from the included snapshot or select Import Excel. Only trusted Spring 2026 UMT files under 2 MB with AI and DS tabs and the same 454 course rows in the same order are supported. Keep course codes, section labels and column layout unchanged. The course load tab is ignored. Use 12-hour academic times with rooms in parentheses. Instructor names become local T codes. Duplicate names can collapse and aliases can split. The DS course titles are supplied by the mapped template.
5. Select a program, semester and section. Click a meeting or review entry to edit. The automatic move checkbox unlocks a core meeting when a room and instructor are both known. Do not unlock split labs without checking membership. Availability accepts multiple instructor or room blocks. Set section enrollment and room seats under Capacity. Unknown seats and enrollment remain unverified.
6. Repair conflicts favors fewer changes. Shorten gaps may move many meetings and may increase individual sections' gaps. Review the latest change list before saving. Undo retains up to 15 versions in memory. Save project downloads JSON with all edits, limits and blocks. Open project restores it. Reloading discards unsaved edits. Export CSV downloads all scheduled entries including reservations. Print covers the selected section. The Benchmark tab and earlier reports are separate static snapshots.

## Evidence and limitations
The original workbook on the laptop matched all 670 stored timed entries and 57 untimed rows after normalization. The raw workbook and name mapping are excluded. No automatic scheduling of untimed courses is attempted. Keep projects and exports private. Real faculty availability, enrollment, travel, prayer breaks, special equipment and room limits must be confirmed before adoption.

Run python -m unittest discover -s tests -v. For the optional engine in PowerShell set $env:PYTHONPATH to the absolute packages directory before running tests. See evidence/studio.json and evidence/tests.txt. In one CP-SAT run on the original input, repair moved 2 meetings and left 7 of 9 flags. Compact moved 130 meetings and reduced combined gaps from 334 h 15 min to 295 h 15 min. These are section totals including breaks. Results may vary with the eight-second search budget. FEASIBLE means no proof of optimality. OPTIMAL applies only to the modeled choices.

This is a trusted local prototype with no multiuser authentication. Use synthetic examples for public demonstrations unless cleared. Verify the report and actual team contributions before submission.

## Earlier milestones
# ChronoAI V5 / Joint AI and Data Science study

Open Combined.html directly or select AI + DS after launching Start.bat. Choose a program, semester, group and method. Shared resource bookings follow the method selector. Use Export CSV for a single section or evidence/combined.csv for all 670 records, including fixed reservations. Edit data in the React dashboard still operates on the separate synthetic example.

## Reproduce and interpret
Run python combined.py and python -m unittest discover -s tests -v. The report is a snapshot of Spring 2026, not a live workbook import. The ds-groups.tsv crosswalk assigns the 113 DS rows in department.tsv to semester groups or fixed reservations. Fields are group, course code, source section and course title. Row order and code/section alignment matter. Group membership for supporting courses is inferred from surrounding blocks. The third-year and later elective choices cannot be inferred for individual students.

The joint run uses the same interval checks and local search described in DEPARTMENT.md. It promotes 150 DS entries from reservations to their 13 section groups alongside 470 listings from 39 AI groups. The 50 bridge and elective reservations remain fixed. Both departments share one occupancy model. The same instructor token and room ID block competing bookings across programs. Pseudonyms come from normalized names, so confirm identities and aliases before operational use.

Of 620 timed entries, 293 are eligible to move. Rows with missing resources, ambiguous groups, atypical durations and flagged overlaps stay fixed. There are 57 untimed group rows outside the schedule. Four of nine flagged pairs involve split labs. These are review items. The audit tests overlap pairs involving at least one section entry and excludes pairs between external reservations alone. The solver cannot confirm capacity, actual availability, walking time or prayer breaks. Results are conditional and do not establish global optimality.

The original total of 334 h 15 min compares with 370 h 15 min for greedy and 304 h 30 min after optimization. Totals sum gaps per section including normal breaks, without multiplying by enrollment. 21 changes help 16 groups and leave 36 unchanged. AI and DS savings are 19 h 15 min and 10 h 30 min. Compare only against the joint input. Earlier experiments used different reservations or start domains. Do not publish the pseudonymized records without permission.

## Earlier versions

# ChronoAI V4 / AI department
Open Department.html directly to review the 39-group study. See DEPARTMENT.md for details. Earlier releases and the synthetic editor remain available below.

# ChronoAI V3 / UMT pilot
Open UMT.html directly for the Spring 2026 pilot. Read PILOT.md for the data assumptions and test results. Start.bat opens the separate synthetic editor with a link to the UMT study.

# ChronoAI B01 / Dashboard edition
Build a university timetable, compare two schedulers and repair disruptions offline.

## Windows quick start
Extract the entire ZIP. Double-click Start.bat with Python 3.10+ on PATH, or run python server.py from this directory. Keep its terminal open while using the dashboard. If the browser does not launch, open the printed loopback address. Stop with Ctrl+C. No npm or pip setup is needed to run the included bundle.

1. The first launch generates a synthetic week. Later launches restore the latest successful run from runs.sqlite.
2. Switch sections or click a meeting to close its room or mark its teacher absent for that period. Review the moved meetings immediately after repair.
3. Under Edit data, change meetings, capacities, class sizes or preferred periods. Generate timetable saves a new successful schedule. Unsaved edits are lost on reload or successful repair. Remove closures under Blocked and regenerate.
4. Export CSV for the current section. Evaluation compares all sections and downloads a full JSON snapshot.
5. To demonstrate failure, set A-302 to 40 seats while A9 has 47 students. The app retains the previous result. Restore capacity to 55 and generate.

Use only synthetic data. The local service has no authentication. Do not expose it to a network. For UI development only, install the dependencies in package.json and run npm run build. The source is ui.jsx. Keep the bundled licenses with redistributions.

## Command-line reports
The separate Python CLI writes numbered folders with HTML, CSV and JSON. Open evidence/index.html to preview the original sample report.

From PowerShell in the extracted folder, run each example independently.

~~~powershell
python app.py --open
python app.py evidence/result.json --close Sara 9 --open
python app.py evidence/result.json --close C-201 9 --open
python -m unittest discover -s tests -v
~~~

Slot 9 means Wednesday at 09:30. Index days from Monday at 0 and add the period index to four times the day. Periods 0–3 start at 08:00, 09:30, 11:00 and 13:00. To accumulate closures pass the last run's result.json. A block lasts one period.

## Fresh input
Copy sample.json to demo.json and add ["A9","Data Ethics","Sara"] as a new row inside classes. Run python app.py demo.json --open. To show failure, reduce A-302 to 40 seats. A9 needs 47. For preferences use period numbers, for example [0,1] for mornings. Empty preferences score zero. Keep names alphanumeric at the start. Only open trusted local files.

## Results
The included 30-meeting run achieved 30 preferred periods vs 16 for first fit. Both placed all meetings with zero conflicts and zero gaps. Times in evidence/result.json measure one run, excluding storage and export. Both independent repairs moved one meeting. See tests and FLOW.md for details.

## Status
Synthetic educational prototype. The React dashboard uses custom Python constraint search. OR-Tools is pending. SQLite is local and unencrypted. Use synthetic data only. The final course submission still needs real team contributions, GitHub history and a recorded demo.
