#!/usr/bin/env python3
"""Render theme-aware SVG contribution calendars using the GitHub GraphQL API."""
import argparse
import datetime as dt
import html
import json
import os
import pathlib
import urllib.request

QUERY = """
query Calendar($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel weekday } }
      }
    }
  }
}
"""
PALETTES = {
    "dark": {
        "background": "#0d1d2a", "border": "#294959", "text": "#e4f4f1",
        "muted": "#a8c8d0", "colors": ["#1b3140", "#18584e", "#1d8873", "#36be9b", "#79f3ce"],
    },
    "light": {
        "background": "#f2f7f6", "border": "#a6c7ca", "text": "#173642",
        "muted": "#4b6973", "colors": ["#e0e9e7", "#b1dcd0", "#6dbfa8", "#299879", "#006d52"],
    },
}
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
          "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def fetch_calendar(login, token):
    if not token:
        raise ValueError("GITHUB_TOKEN must be supplied via the environment")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "verma-verse-profile-calendar"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=25) as res:
        payload = json.load(res)
    if payload.get("errors"):
        raise RuntimeError("GitHub returned GraphQL errors; check token access and account name")
    calendar = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    if not calendar["weeks"]:
        raise ValueError("GitHub returned an empty calendar")
    return calendar


def render(calendar, theme):
    p = PALETTES[theme]
    weeks = calendar["weeks"]
    if not 1 <= len(weeks) <= 55:
        raise ValueError("Unexpected contribution calendar length")
    days = [day for week in weeks for day in week["contributionDays"]]
    if not days:
        raise ValueError("No contribution days returned")
    dates = [dt.date.fromisoformat(day["date"]) for day in days]
    total = int(calendar["totalContributions"])
    if total < 0:
        raise ValueError("Negative contribution total")
    esc = html.escape
    # Keep cells within the panel even if the API returns a partial extra week.
    spacing, cell_size = 15, 11
    x0, y0 = 80, 87
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="226" viewBox="0 0 960 226" role="img" aria-labelledby="title desc">',
        '<title id="title">GitHub-visible contribution calendar</title>',
        f'<desc id="desc">{total} contributions displayed by GitHub between {min(dates)} and {max(dates)}.</desc>',
        f'<rect x=".5" y=".5" width="959" height="225" rx="12" fill="{p["background"]}" stroke="{p["border"]}"/>',
        '<g font-family="ui-monospace,Consolas,monospace">',
        f'<text x="24" y="35" font-size="19" font-weight="bold" fill="{p["text"]}">Contribution calendar</text>',
        f'<text x="936" y="35" text-anchor="end" font-size="16" font-weight="bold" fill="{p["text"]}">{total:,} contributions</text>',
        f'<text x="24" y="55" font-size="11" fill="{p["muted"]}">{min(dates)} — {max(dates)} · GitHub-visible activity</text>',
    ]
    for label, weekday in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        parts.append(f'<text x="24" y="{y0 + weekday*spacing+9}" font-size="11" fill="{p["muted"]}">{label}</text>')
    last_month = None
    last_label_index = -10
    for i, week in enumerate(weeks):
        for day in week["contributionDays"]:
            date = dt.date.fromisoformat(day["date"])
            weekday = int(day["weekday"])
            count = int(day["contributionCount"])
            if not 0 <= weekday <= 6 or count < 0:
                raise ValueError("Unexpected contribution day")
            x, y = x0 + i * spacing, y0 + weekday * spacing
            month = (date.year, date.month)
            if month != last_month and i - last_label_index >= 3:
                parts.append(f'<text x="{x}" y="77" font-size="10" fill="{p["muted"]}">{date:%b}</text>')
                last_label_index = i
                last_month = month
            color = p["colors"][LEVELS[day["contributionLevel"]]]
            hint = esc(f"{date}: {count} contribution(s)")
            parts.append(f'<rect x="{x}" y="{y}" width="{cell_size}" height="{cell_size}" rx="2" fill="{color}"><title>{hint}</title></rect>')
    parts.append(f'<text x="24" y="210" font-size="10" fill="{p["muted"]}">Daily counts, refreshed from GitHub</text>')
    parts.append(f'<text x="798" y="210" font-size="10" fill="{p["muted"]}">Less</text>')
    for i, color in enumerate(p["colors"]):
        parts.append(f'<rect x="{830+i*15}" y="200" width="11" height="11" rx="2" fill="{color}"/>')
    parts.append(f'<text x="936" y="210" text-anchor="end" font-size="10" fill="{p["muted"]}">More</text></g></svg>')
    return "\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--login", default="verma-verse")
    parser.add_argument("--output", type=pathlib.Path, default=pathlib.Path("assets"))
    args = parser.parse_args()
    calendar = fetch_calendar(args.login, os.environ.get("GITHUB_TOKEN"))
    # Render both before touching any tracked assets, preserving previous graphics
    # if the API or renderer fails.
    results = {theme: render(calendar, theme) for theme in PALETTES}
    args.output.mkdir(parents=True, exist_ok=True)
    for theme, content in results.items():
        (args.output / f"contributions-{theme}.svg").write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
