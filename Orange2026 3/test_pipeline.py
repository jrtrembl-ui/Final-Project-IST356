import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
import pandas as pd
from pipeline import ROOT, clean, run, summarize


class SeasonTests(unittest.TestCase):
    def setUp(self):
        self.raw = pd.read_csv(ROOT / "schedule.csv")
        self.games = clean(self.raw).set_index("opponent")

    def test_rank(self):
        self.assertEqual(self.games.loc["SMU", "site"], "Home")

    def test_boundary(self):
        self.assertTrue(self.games.loc["Louisville", "one_score"])
        self.assertFalse(self.games.loc["Pittsburgh", "one_score"])
        self.assertEqual(self.games.loc["UConn", "margin"], 1)

    def test_home(self):
        home = summarize(self.games).set_index("site").loc["Home"]
        self.assertEqual((home.wins, home.losses, home.avg_margin, home["median"]), (2, 4, 2.5, -4))

    def test_invalid(self):
        for bad in [self.raw.assign(su_pts=-1), self.raw.assign(date="Oct 04"),
                    self.raw.drop(columns="city"), self.raw.assign(opp_pts=None)]:
            with self.assertRaises(ValueError):
                clean(bad)

    def test_report(self):
        with TemporaryDirectory() as folder:
            run(folder=Path(folder))
            html = (Path(folder) / "report.html").read_text(encoding="utf-8")
            self.assertEqual(html.count('class="row"'), 12)
            self.assertIn("2–4", html)
