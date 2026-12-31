# Engineering decisions
- Fixed periods make conflicts easy to verify. Variable-length labs are outside this milestone.
- Use explicit Python search for explainability and offline tests. Dependency downloads were blocked. Compare with OR-Tools later using the same audit.
- SQLite retains successful snapshots in runs.sqlite. CSV provides spreadsheet interoperability. The portable report needs no web server.
- Limit input to 80 meetings and search to a three-second backtracking budget. Local improvement is separate. The objective favors stability during repair. These weights are design choices, not university policy.


## Dashboard edition
Use a bundled React client and a Python loopback service. They reuse the CLI solver without requiring network access. The client cannot choose arbitrary file paths. No remote hosting or shared authentication is included.


## UMT pilot
Hold rooms and days constant to avoid inventing room capacity or new travel days. Keep incomplete supporting courses fixed. See PILOT.md.


## Department study
Preserve ambiguous overlaps instead of guessing membership. See DEPARTMENT.md for assumptions.


## Joint study
Promote DS reservations to movable cohorts only when the matching row has the required resources. Preserve the earlier AI study separately.


## Schedule studio
Start choices come from observed weekday/duration combinations. Day and duration are fixed. Reassignment to another room is considered only on a constraint violation, with known enrollment, entered seats and a matching course code and duration in that room. CP-SAT encodes exactly one option per movable entry, forbids new overlaps and penalizes existing ones. Compact minimizes section-day spans before move count. Repair prioritizes overlap reduction then move count. Fixed entries may still conflict. A separate audit rejects new flags. If solving fails, local search is used.


## Available rooms
Keep unverified rooms visible because the source timetable omits most capacity information. Show previous course use as a hint only. Never assume room equipment or external availability.


## Time preview
Use explicit approval to propose alternative days or fixed meetings when same-day repair stalls. Unknown instructors cannot be validated.
