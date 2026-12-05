"""Dry run of the mission_no_title_term rule. Writes nothing to site/, enables nothing.
Pulls only employers tagged `mission: true` in companies.yml (feed cache preferred, sitemap pages cached),
scores each job with the rule off and on, and prints the jobs only the "on" run keeps.
Usage: python scripts/dry_run_mission.py"""
import sys
from datetime import date
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch, score, sitemap_jobs  # noqa: E402
from run import MAX_AGE_DAYS, age_cutoff, norm  # noqa: E402

LIMIT = 40
_get = fetch.get_json
fetch.get_json = lambda url, headers=None, ttl=0: _get(url, headers, ttl=10**9)  # use any cached feed, however old


def main():
    co = yaml.safe_load((fetch.ROOT / "companies.yml").read_text())
    tagged = [(a, r) for a, rows in co.items() for r in rows or [] if isinstance(r, dict) and r.get("mission")]
    print(f"tagged employers: {len(tagged)}")
    print("; ".join(r["name"] for _, r in tagged))
    raw = []
    for ats, r in tagged:
        try:
            raw += sitemap_jobs.fetch_employer(r, log=lambda *_: None)[0] if ats == "sitemap" else fetch.FETCHERS[ats](r["slug"], r["name"])
        except Exception as e:
            print(f"  error {r['name']}: {e}")
    off, on = score.load_keywords(), score.load_keywords()
    on["mission_no_title_term"] = True
    today, cutoff = date.today(), age_cutoff(date.today())
    added, seen = [], set()
    for j in raw:
        j["mission"] = True
        if not j["url"] or not j["title"] or (j["posted"] or today.isoformat()) < cutoff:
            continue
        if score.evaluate(j, off)[0] or not score.evaluate(j, on)[0]:
            continue
        k = (norm(j["company"]), norm(j["title"]), norm(j["loc"]))
        if k not in seen:
            seen.add(k)
            added.append(j)
    added.sort(key=lambda j: j["posted"] or "", reverse=True)
    print(f"pulled {len(raw)} jobs from tagged employers; would add {len(added)}")
    for j in added[:LIMIT]:
        print(f"{j['company']} | {j['title']} | {j['loc'][:50]} | {j['posted'] or 'no date'}")
    if len(added) > LIMIT:
        print(f"(showing the {LIMIT} most recent of {len(added)})")


if __name__ == "__main__":
    main()
