# Development guide
Read SPEC.md and FLOW.md. Keep input checks and baseline in model.py, search in search.py, persistence in app.py and report rendering in report.html. Use Python 3.10+ and synthetic inputs or the approved local pseudonymized pilot. Keep raw spreadsheets private. Avoid secrets or identifiable student records. Never weaken constraints to improve timing. Run python -m unittest discover -s tests -v and regenerate evidence when behavior changes. Record AI assistance and trade-offs.


## Department study
Use the pseudonymized department snapshot only locally. Run department.py after solver changes.


## Joint study
Regenerate Combined.html with python combined.py. Keep all datasets private.


## Schedule studio
V6 entry point is server.py /studio. Do not commit packages or raw workbook files. Run the suite with and without optional CP-SAT.
