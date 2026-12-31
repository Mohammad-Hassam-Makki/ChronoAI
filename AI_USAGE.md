# AI use
Codex generated this initial implementation from the B01 brief and the request “Ok start” following the agreed planning discussion. Work included a synthetic dataset, a baseline, CSP search, validation, exports, tests and documentation. Package downloads failed. A regression test exposed a SQLite handle left open on Windows. Explicit connection closing fixed cleanup and the suite was rerun.
Students should record their own prompts, corrections and independent verification as they develop the project. No student review is claimed.


## Dashboard edition
Codex added the React dashboard and loopback API. Local cached packages supplied React, React DOM, scheduler and esbuild. The browser stalled, so a simulated DOM smoke test checked section counts and navigation. Visual verification remains pending.


## UMT pilot
Codex parsed extracted timetable text, removed names, corrected wrapped course titles, implemented a six-day pilot and tested the report in a simulated DOM. See PILOT.md for verification limits.


## Department study
Codex grouped extracted workbook text by semester and section, pseudonymized instructors and implemented the interval study. Validate inferred memberships with the department before operational use.


## Joint study
Codex inferred DS group blocks from extracted text and validated row alignment. All 156 section views and 96 booking views were exercised in a simulated DOM only.


## Schedule studio
Codex implemented import, editing, constraints and CP-SAT. A strict first model was infeasible. Preserving only existing overlap pairs as penalized choices enabled partial repair. A time-limited compact run increased waiting, so a local warm start and a no-increase guard were added. Original workbook tested through loopback. Studio exercised via jsdom against Python. Visual browser rendering was not confirmed.


## Available rooms
Codex implemented room ranking and checked partial intersections, adjacency, capacity, blocked intervals, mixed conflicts and a simulated DOM reassignment and undo with the real workbook.


## Time preview
Codex tested an edited project using a separate copy and simulated browser controls.
