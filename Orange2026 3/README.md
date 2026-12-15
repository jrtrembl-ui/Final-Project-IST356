# Syracuse football | Did the Orange play better at home in 2026?

For Syracuse fans and players, this project compares records, average scoring margins and one-score games by venue. Python reads a local season snapshot, pandas cleans and groups the games, and a standalone HTML chart reads the resulting CSVs. Syracuse won more games away (3–3) than at home (2–4), yet the average home margin was +2.5 compared with −4 away. The 66–3 opener pulls the home average up. Median margins were −4 at home and −1 away. A single season cannot isolate the effect of playing at home.

## Run on Mac
Use Python 3.11 or 3.12. Open a terminal inside the unzipped Orange2026 folder.

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python pipeline.py
    open output/report.html
    python -m unittest -v

On later runs activate the environment again and run python pipeline.py. Refresh the browser after rebuilding. The output folder is regenerated and can be removed before a demo.

## Source and definitions
[schedule.csv](schedule.csv) is a manual transcription of all 12 final scores from [Syracuse University Athletics](https://cuse.com/sports/football/schedule/2026). Cities are shortened. Opponent points come first. Acquisition uses read_csv, not live scraping. The input uses English month abbreviations and assumes the 2026 calendar year.

- output/games.csv contains dated games, cleaned opponent names, site, points, signed margin, win and one_score flags. A final difference of 8 or less in either direction counts as one score. OT scores are final.
- output/summary.csv contains one row per site. The median averages the two middle margins for each six-game group.
- output/report.html displays the saved tables as records and a diverging bar chart. Bar length is relative to the largest absolute margin.

## Development and AI use
Run python history/first_pass.py to see the exploratory version. It reports means alone. The 2026 revision adds records and medians to reveal how much the opener affects the comparison. The code retains a neutral category for vs games outside Syracuse, unused this season.

OpenAI ChatGPT (Codex) adapted the 2024 project for 2026, transcribed the official schedule, ran the first pass, added medians, updated the pipeline, dashboard, tests and notes, and ran the tests. The original code and exploratory version were also AI-generated. Document any additional tools or changes you make.
