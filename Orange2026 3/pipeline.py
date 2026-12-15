"""Build the 2026 Syracuse football report from the saved schedule."""
from pathlib import Path
from html import escape
import pandas as pd

ROOT = Path(__file__).resolve().parent


def clean(raw):
    fields = ["date", "matchup", "city", "opp_pts", "su_pts"]
    if not set(fields).issubset(raw.columns):
        raise ValueError(f"Expected columns: {fields}")
    g = raw[fields].copy()
    if g.empty or g.isna().any().any():
        raise ValueError("Empty schedule or missing value")
    g["date"] = pd.to_datetime(g.date.str.strip() + " 2026", format="%b %d %Y")
    if g.date.duplicated().any():
        raise ValueError("Duplicate game date")
    for field in ["su_pts", "opp_pts"]:
        values = pd.to_numeric(g[field])
        if not ((values >= 0) & (values % 1 == 0)).all():
            raise ValueError("Scores must be nonnegative integers")
        g[field] = values.astype(int)
    g["margin"] = g.su_pts - g.opp_pts
    if g.margin.eq(0).any():
        raise ValueError("Tied score: check final result")
    parts = g.matchup.str.strip().str.extract(r"^(vs|at)\s+(?:#\d+\s+)?(.+)$")
    if parts.isna().any().any() or g.city.str.strip().eq("").any():
        raise ValueError("Check matchup prefix and city")
    g["opponent"] = parts[1]
    g["site"] = parts[0].map({"vs": "Neutral", "at": "Away"})
    g.loc[g.city.str.strip() == "Syracuse", "site"] = "Home"
    g["win"] = g.margin > 0
    g["one_score"] = g.margin.abs() <= 8
    return g.sort_values("date").drop(columns="matchup")


def summarize(games):
    table = games.groupby("site").agg(
        games=("margin", "size"), wins=("win", "sum"),
        avg_margin=("margin", "mean"), median=("margin", "median"), close_games=("one_score", "sum"))
    table["losses"] = table.games - table.wins
    return table.round(2).reset_index()


def report(folder):
    games = pd.read_csv(folder / "games.csv")
    summary = pd.read_csv(folder / "summary.csv")
    cards = "".join(
        f"<section>{s.site}<b>{s.wins}–{s.losses}</b>{s.avg_margin:+.2f} avg margin<br>{s.median:+.1f} median"
        f"<br>{s.close_games} of {s.games} within 8</section>"
        for s in summary.itertuples())
    scale = games.margin.abs().max()
    rows = []
    for g in games.itertuples():
        side, color = ("right", "#be4513") if g.margin < 0 else ("left", "#146a70")
        rows.append(f"""<div class="row"><span>{g.date[5:]} · {escape(g.opponent)}
        <small>{g.site}</small></span><div class="track"><i style="{side}:50%;
        width:{abs(g.margin)*50/scale}%;background:{color}"></i></div>
        <strong>{g.margin:+}</strong></div>""")
    page = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
    <title>Orange | 2026 margins</title><style>
    body{font:16px system-ui;color:#142841;background:#f5f6f9;margin:4% auto;width:min(92%,900px)}
    header{color:#b73e09;font-weight:bold;letter-spacing:2px}h1{margin:8px 0}
    article{display:flex;gap:2%;margin:20px 0}section{background:white;padding:2%;flex:1;
    border-top:4px solid #f67631;font-size:14px}b{display:block;font-size:28px}
    .row{display:grid;grid-template-columns:42% 48% 10%;align-items:center;
    padding:7px 0;border-bottom:1px solid #dde2eb}small{color:#516681}
    .track{position:relative;background:linear-gradient(90deg,transparent 49.8%,#8996a6 50%,transparent 50.2%);
    height:20px}i{position:absolute;top:4px;height:12px}strong{text-align:right}
    </style><header>SYRACUSE FOOTBALL / 2026</header><h1>How did the Orange fare by venue?</h1>
    Records show wins–losses. Average margin = Syracuse points minus opponent points.
    <article>""" + cards + """</article>Losses extend left of zero. Wins extend right.
    <div>""" + "".join(rows) + """</div>"""  + """<footer>Source · Syracuse Athletics, 2026 schedule.
    Includes overtime.</footer>"""
    (folder / "report.html").write_text(page, encoding="utf-8")


def run(source=ROOT / "schedule.csv", folder=ROOT / "output"):
    games = clean(pd.read_csv(source))
    folder.mkdir(exist_ok=True, parents=True)
    games.to_csv(folder / "games.csv", index=False)
    summary = summarize(games)
    summary.to_csv(folder / "summary.csv", index=False)
    report(folder)
    print(summary.to_string(index=False))
    print(folder / "report.html")


if __name__ == "__main__":
    try:
        run()
    except (ValueError, OSError, AttributeError) as error:
        raise SystemExit(f"Pipeline failed: {error}")
