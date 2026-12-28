import pathlib
import unittest
import xml.etree.ElementTree as ET

from generate_contributions import render, fetch_calendar

NS = {"s": "http://www.w3.org/2000/svg"}
FIXTURE = {"totalContributions": 3, "weeks": [{"contributionDays": [
    {"date": "2026-01-04", "weekday": 0, "contributionCount": 0, "contributionLevel": "NONE"},
    {"date": "2026-01-05", "weekday": 1, "contributionCount": 3, "contributionLevel": "SECOND_QUARTILE"},
]}]}


class CalendarTests(unittest.TestCase):
    def test_both_themes(self):
        for theme in ("dark", "light"):
            root = ET.fromstring(render(FIXTURE, theme))
            self.assertEqual(len(root.findall(".//s:rect/s:title", NS)), 2)
            self.assertIn("3 contributions", root.find("s:desc", NS).text)

    def test_missing_token(self):
        with self.assertRaises(ValueError):
            fetch_calendar("verma-verse", None)

    def test_empty_calendar(self):
        with self.assertRaises(ValueError):
            render({"totalContributions": 0, "weeks": []}, "dark")

    def test_svg_assets_well_formed(self):
        assets = pathlib.Path(__file__).resolve().parents[1] / "assets"
        for filename in ("hero-dark.svg", "hero-light.svg", "contributions-dark.svg", "contributions-light.svg"):
            ET.parse(assets / filename)


if __name__ == "__main__":
    unittest.main()
