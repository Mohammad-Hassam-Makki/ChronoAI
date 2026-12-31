# B01 · Weekly timetable
For a coordinator scheduling three synthetic sections, assign every meeting to one room and one of four periods each weekday. A repeated row represents another meeting of the course. Inputs are JSON. Teacher preferences use zero-based period indices. Blocked resources pair a room or instructor with a zero-based weekly slot (4 × day + period).

## Acceptance
- Each row gets one seat-capable room. Never double-book a room, teacher or section. Separate repeated section/course meetings by day.
- Compare first-fit greedy and constrained search on identical data. Report coverage, conflicts, preference hits, internal idle periods and wall time.
- On closure, keep unaffected assignments where possible. Report changed meetings. Never silently accept an incomplete repair.
- Export a section schedule and retain successful runs locally. Demonstrate impossible inputs and explain search limits.

## Architecture
Browser → local Python application → validated dataset → both solvers → independent checks → SQLite run log and JSON output → timetable and export. No authentication or remote deployment in this single-user prototype.
