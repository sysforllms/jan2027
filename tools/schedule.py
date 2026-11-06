#!/usr/bin/env python3
"""Pre-render step: build schedule.qmd from _data/schedule-<cohort>.yml.

The cohort comes from QUARTO_PROFILE (for example 2027-01). Without a profile,
the newest schedule file is used. instructor/tools/release.py writes the data files.
"""
from __future__ import annotations

import datetime as dt
import os
import re
from pathlib import Path

import yaml

SITE = Path(__file__).resolve().parents[1]
DATA = SITE / "_data"
COLAB = "https://colab.research.google.com/github/{repo}/blob/main/{path}"
BADGE = ('<a class="colab-badge" href="{url}"><img src="https://colab.research.google.com/assets/colab-badge.svg" '
         'alt="Open in Colab"></a>')


def is_draft(qmd: Path) -> bool:
    if not qmd.exists():
        return True
    m = re.match(r"^---\n(.*?)\n---", qmd.read_text(), re.S)
    return bool(m and (yaml.safe_load(m.group(1)) or {}).get("draft"))


def pick_cohort() -> str | None:
    profile = os.environ.get("QUARTO_PROFILE", "")
    for name in profile.split(","):
        if (DATA / f"schedule-{name.strip()}.yml").exists():
            return name.strip()
    files = sorted(DATA.glob("schedule-*.yml"))
    return files[-1].stem.removeprefix("schedule-") if files else None


def fmt(day: str) -> str:
    return dt.date.fromisoformat(day).strftime("%a %d %b")


def main() -> None:
    cohort = pick_cohort()
    lines = ["---", 'title: "Schedule"', "toc: false", "---", ""]
    if cohort is None:
        lines.append("The schedule is published once the cohort calendar is set.")
        (SITE / "schedule.qmd").write_text("\n".join(lines) + "\n")
        return
    data = yaml.safe_load((DATA / f"schedule-{cohort}.yml").read_text())
    repo = data["code_repo"]
    lines += [f"Cohort {cohort}. Sessions meet twice a week; weeks {', '.join(map(str, data['buffer_weeks']))} are buffer weeks.",
              f"Code: [{repo}](https://github.com/{repo}).", "",
              '<table class="table schedule-table">',
              "<thead><tr><th>Week</th><th>Date</th><th>Session</th><th>Slides</th><th>Lab</th><th>Assignment</th></tr></thead>",
              "<tbody>"]
    seen_weeks = set()
    for s in data["sessions"]:
        for b in data["buffer_weeks"]:
            if b < s["week"] and b not in seen_weeks:
                seen_weeks.add(b)
                lines.append(f'<tr><td>{b}</td><td></td><td colspan="4"><em>Buffer week</em></td></tr>')
        seen_weeks.add(s["week"])
        sdir = SITE / "sessions" / s["id"]
        title = f'{s["number"]} {s["title"]}'
        session = title if is_draft(sdir / "index.qmd") else f'<a href="sessions/{s["id"]}/index.html">{title}</a>'
        slides = "" if is_draft(sdir / "slides.qmd") else (
            f'<a href="sessions/{s["id"]}/slides.html">HTML</a>'
            f' · <a href="sessions/{s["id"]}/slides.pdf">PDF</a>')
        if s.get("lecture"):
            slides += (" · " if slides else "") + BADGE.format(url=COLAB.format(repo=repo, path=s["lecture"]))
        labs = []
        for lab in s["labs"]:
            if lab["released"]:
                due = f'<br><small>due {fmt(lab["due"])}</small>' if lab.get("due") else ""
                labs.append(BADGE.format(url=COLAB.format(repo=repo, path=lab["path"])) + f' <small>{lab["runtime"]}</small>{due}')
            else:
                labs.append(f'<small>releases {fmt(lab["release"])}</small>')
        tasks = []
        for a in s["assignments"]:
            if a["released"]:
                tasks.append(f'<a href="https://github.com/{repo}/tree/main/assignments/{a["id"]}">{a["title"]}</a>'
                             f'<br><small>due {fmt(a["due"])}</small>')
            else:
                tasks.append(f'{a["title"]}<br><small>releases {fmt(a["release"])}</small>')
        lines.append(f'<tr><td>{s["week"]}</td><td>{fmt(s["date"])}</td><td>{session}</td><td>{slides}</td>'
                     f'<td>{"<br>".join(labs)}</td><td>{"<br>".join(tasks)}</td></tr>')
    for b in data["buffer_weeks"]:
        if b not in seen_weeks:
            lines.append(f'<tr><td>{b}</td><td></td><td colspan="4"><em>Buffer week</em></td></tr>')
    lines += ["</tbody>", "</table>"]
    (SITE / "schedule.qmd").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
