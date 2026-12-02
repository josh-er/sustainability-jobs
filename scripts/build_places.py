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
KEYWORDS = ["sustainability analyst", "ESG analyst"]
# (site, DC url template, remote url template, test status). {k} = url-encoded keywords.
SEARCHES = [
    ("LinkedIn", "https://www.linkedin.com/jobs/search/?keywords={k}&location=Washington%2C%20DC",
     "https://www.linkedin.com/jobs/search/?keywords={k}&location=United%20States&f_WT=2", "Not tested (this site is never fetched)."),
    ("Indeed", "https://www.indeed.com/jobs?q={k}&l=Washington%2C+DC", "https://www.indeed.com/jobs?q={k}&l=Remote",
     "Not tested (this site is never fetched)."),
    ("Idealist", "https://www.idealist.org/en/jobs?q={k}&searchMode=true&location=Washington%2C%20DC",
     "https://www.idealist.org/en/jobs?q={k}&searchMode=true&locationType=REMOTE",
     "Search words checked; the location and remote filters are untested."),
    ("Climatebase", "https://climatebase.org/jobs?l=Washington%2C+DC&q={k}&p=0", "https://climatebase.org/jobs?l=&q={k}&p=0&remote=true",
     "Not tested (the site blocks automated requests)."),
    ("USAJobs", "https://www.usajobs.gov/search/results/?k={k}&l=Washington%2C%20DC",
     "https://www.usajobs.gov/search/results/?k={k}&remote=True",
     "The page opens; the search words and filters could not be checked (the page builds its results in the browser)."),
]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def pulled_names():
    co = yaml.safe_load((ROOT / "companies.yml").read_text()) or {}
    return {norm(r["name"]) for rows in co.values() for r in rows or [] if isinstance(r, dict) and "name" in r}


def searches_html(esc):
    import urllib.parse
    out = ['<section class="place-group searches"><h2>Ready-made searches</h2>',
           '<p class="place-note">Each link opens a search in your own browser. The searches are for sustainability analyst and ESG analyst, '
           'in Washington DC or remote.</p><ul class="place-list">']
    for site, dc, rem, status in SEARCHES:
        links = []
        for kw_ in KEYWORDS:
            q = urllib.parse.quote(kw_) if site in ("LinkedIn", "Idealist", "USAJobs") else urllib.parse.quote_plus(kw_)
            for label, tpl in (("Washington DC", dc), ("remote", rem)):
                links.append(f'<a href="{esc(tpl.format(k=q), quote=True)}" target="_blank" rel="noopener noreferrer">'
                             f'{esc(kw_)}, {label}<span class="sr-only"> (opens in a new tab)</span></a>')
        out.append(f'<li class="place"><span class="place-name">{esc(site)}</span>'
                   f'<span class="search-links">{" ".join(links)}</span><span class="meta"><span>{esc(status)}</span></span></li>')
    out.append("</ul></section>")
    return "\n".join(out)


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
{searches_html(esc)}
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
