# Data flow
~~~mermaid
flowchart TD
  A[JSON or prior run] --> B[Validate names and limits]
  B --> C[First-fit greedy]
  B --> D[Filter room and time domains]
  D --> E[Backtracking and local improvement]
  C --> F[Independent audit]
  E --> F
  F --> G[SQLite and JSON]
  G --> H[HTML and CSV]
~~~
In model.py, domains filter capacity and closures. Each search variable is a class row with candidate slot-room pairs. Four occupancy keys forbid room, instructor and section clashes and same-day repeats of a course within a section. Greedy takes the earliest legal pair in input order and skips rows with no candidate.

In search.py, visit chooses the smallest remaining domain (heuristic search), rejects empty domains and undoes decisions on failure (CSP). Cost ranks alternatives using 5 points per missed preference and 1 per section gap. Moving a prior assignment adds 1000. The incremental gap term compares only the affected day because other days stay fixed after removing a meeting. Four local passes accept strict improvements (utility-based decisions).

Repair tries keeping all still-valid assignments, then releases them if that search proves infeasible. Timeout means unknown. app.py records only successful optimized runs. The report compares a fresh greedy schedule with the proposed schedule. Moved counts refer to the prior optimized schedule.


## Dashboard edition
Dashboard path: Start.bat launches server.py. GET /latest restores a local snapshot. POST /solve sends either data or a run ID and resource block. The server reloads prior assignments from SQLite for repair. The UI renders returned JSON. Only CLI runs write numbered folders.


## UMT pilot
Pilot path: anonymized pilot.json to umt.compare to render_pilot.py to UMT.html and evidence/comparison.json. The UMT report is separate from SQLite.


## Department study
department.tsv feeds department.solve, which emits the standalone Department.html and evidence/department.json.


## Joint study
department.tsv plus ds-groups.tsv feed department.solve(combined=True). combined.py renders Combined.html and evidence/combined.csv.


## Schedule studio
Studio sends base64 XLSX to /import on loopback. import_umt.sheets_from reads AI and DS. studio.dataset maps names to tokens, verifies course order and builds events through department.load. /plan validates and audits the edited state and runs repair or compact. The browser keeps undo versions and exports JSON or CSV.


## Available rooms
audit computes room alternatives for affected meetings. The room operation validates the requested room against the current submitted project and returns a new audit. The browser commits the single change and retains undo history.
