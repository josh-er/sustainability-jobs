"""Builds site/places.html ("More places to look") from employers_manual.yml.
A static list of employers the pipeline cannot pull, each linking to its careers page.
Entries whose name appears in companies.yml (a pulled source) are left out.
Run by scripts/run.py; also runnable alone: python scripts/build_places.py"""
import html
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
GROUPS = [
    ("workday", "Workday employers", "These careers sites run on Workday, which does not allow automated reading."),
    ("government", "City and county governments", "Local and regional governments and agencies."),
    ("universities_utilities", "Universities and utilities", None),
    ("other", "Other employers", "Own careers pages and systems this site does not read."),
    ("corporations", "Corporations", "Larger companies and organizations (consumer goods, food and beverage, beauty, fashion and retail, "
     "philanthropy and think tanks, finance, real estate, hospitality, tech). A system shown as unknown means the careers page could not be read."),
]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def pulled_names():
    co = yaml.safe_load((ROOT / "companies.yml").read_text()) or {}
    return {norm(r["name"]) for rows in co.values() for r in rows or [] if isinstance(r, dict) and "name" in r}


def render():
    rows = (yaml.safe_load((ROOT / "employers_manual.yml").read_text()) or {}).get("employers") or []
    skip = pulled_names()
    rows = [r for r in rows if norm(r["name"]) not in skip]
    esc = html.escape
    body = []
    for key, title, note in GROUPS:
        items = sorted((r for r in rows if r["group"] == key), key=lambda r: r["name"].lower())
        if not items:
            continue
        body.append(f'<section class="place-group"><details><summary><h2 id="g-{key}">{esc(title)} '
                    f'<span class="place-count">{len(items)}</span></h2></summary>')
        if note:
            body.append(f'<p class="place-note">{esc(note)}</p>')
        body.append('<ul class="place-list">')
        for r in items:
            sys_ = r["system"]
            label = "System unknown" if sys_ == "unknown" else esc(sys_)
            body.append(
                f'<li class="place"><a class="place-name" href="{esc(r["url"], quote=True)}" target="_blank" '
                f'rel="noopener noreferrer">{esc(r["name"])}<span class="sr-only"> (opens in a new tab)</span></a>'
                f'<span class="meta"><span>{esc(r["type"])}</span><span>{label}</span></span></li>')
        body.append("</ul></details></section>")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>More places to look – Sustainability Jobs</title>
<meta name="description" content="Employers whose jobs this site cannot read automatically, with links to their careers pages.">
<link rel="stylesheet" href="style.css">
</head>
<body class="places-page">
<header class="bar">
  <div class="bar-top">
    <h1>More places to look</h1>
    <a class="navlink" href="./">&larr; Back to the jobs</a>
  </div>
</header>
<main class="places">
  <p class="places-intro">The jobs list cannot read these employers automatically. Check their careers pages by hand. Links open in a new tab.</p>
{chr(10).join(body)}
</main>
</body>
</html>
"""


def main():
    out = ROOT / "site" / "places.html"
    out.write_text(render())
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
