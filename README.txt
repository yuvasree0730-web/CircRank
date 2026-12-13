CricRank — Python Data Structures project
Open this folder in VS Code. In terminal:
python -m pip install -r requirements.txt
python -m streamlit run app.py
Demo records are fictional and not official cricket statistics. Import a verified CSV using the included column schema. One row per player/team/competition/season; use a single career scope for career totals. Blank unavailable metrics are excluded from that ranking. Do not mix overlapping career and tournament totals. Awards and titles require separately verified sources. Real data source: https://cricsheet.org/downloads/ (ball-by-ball data, requires aggregation; not automatically imported). The app uses list/dictionary records, linear search and six custom sorting algorithms. No live API. Algorithm tests performed; browser UI not tested.
