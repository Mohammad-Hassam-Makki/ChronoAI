# UMT timetable pilot
Open UMT.html directly, or select UMT pilot on the dashboard. Switch between Original, Greedy and Optimized. Download the selected section as CSV or use the print dialog for PDF. The interactive synthetic editor remains separate. It cannot modify the six-day study.

## Data and scope
The supplied S2026 AI and DS timetable was read as extracted worksheet text. Wrapped course titles were joined before aligning day columns. F2024376 semester four sections A7, A8 and A9 contribute 27 core meetings and 12 fixed periods. Professional Practices has a blank section label and the foreign language sections are C24 to C26. These are associated by row grouping. Technical Elective 1 has no listed hours of attendance, so it is excluded.

Faculty IDs F1 through F9 replace names. pilot.json holds meetings and 265 relevant external occupancy intervals filtered by room or instructor from the extracted rows. An interval can represent a duplicate listing. This is a partial availability model. No raw workbook or name key is included. Pseudonyms and times can still identify individuals to someone with the source. Obtain permission before publishing and keep the synthetic project for public sharing unless cleared.

## Reproduce
Run python render_pilot.py to regenerate the HTML and evidence/comparison.json. Run python -m unittest discover -s tests -v. The optional local command python import_umt.py "path/to/timetable.xlsx" expects trusted AI and DS worksheets, course code in column A and Monday through Saturday in H to M, with the same nine-row groups. It generates imported.html separately. Compare the counts and times before using a different export. The uploaded workbook was available as extracted text only for this implementation. The XLSX reader was tested with a reconstructed layout fixture, not against its original binary.

## Interpretation
All methods retain original days, rooms, instructors and 75 or 150 minute durations. A new start must occur in this cohort for the same duration. A meeting may finish exactly when another starts. No travel buffer is enforced. Greedy considers each core meeting once, keeping all others reserved and choosing its earliest feasible start. The optimizer searches each day separately, prioritizes meetings with fewer choices and prunes overlaps. It considers up to 50,000 search nodes per day. Ties on total gap minutes favor fewer moved meetings. No global optimality claim.

Gap minutes include normal breaks. A gap is the time from one meeting's end to the next start for the same section and day. Sums are section minutes, not student minutes. A day counts once per attending section. Days and total teaching minutes stay constant. The screening checks room, known faculty and section overlaps in the model. Utilization percentages need available room hours. Actual faculty preferences, enrollment, room capacity, prayer breaks, room bookings outside the source and optional courses must be checked before adoption.

The reference run has 1,440 original, 1,890 greedy and 1,230 optimized minutes over 15 section-days. Six changes save 210 minutes. There are no detected interval collisions in these modeled schedules. This result is specific to this dataset.
