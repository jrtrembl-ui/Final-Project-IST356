from pathlib import Path
import pandas as pd

games = pd.read_csv(Path(__file__).resolve().parents[1] / "schedule.csv")
games["home"] = games.matchup.str.startswith("vs ")
games["margin"] = games.su_pts - games.opp_pts
print(games[["matchup", "city", "home", "margin"]])
print(games.groupby("home").margin.mean())
