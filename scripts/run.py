"""Daily run: pull -> score -> dedupe -> site/jobs.json. Exits non-zero (so GitHub emails
Josh) if a source is empty without reason or more than 30% of boards error."""
import concurrent.futures as cf
import json
import re
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch  # noqa: E402
import build_places  # noqa: E402
import sitemap_jobs  # noqa: E402
import score  # noqa: E402

ROOT = fetch.ROOT
MAX_AGE_DAYS = 180   # jobs posted longer ago are dropped (USAJobs itself is queried with DatePosted=60, its maximum)
PREV_URL = "https://josh-er.github.io/sustainability-jobs/jobs.json"


def age_cutoff(today, max_days=None):
    """Oldest allowed posted date (ISO string)."""
    return (today - timedelta(days=MAX_AGE_DAYS if max_days is None else max_days)).isoformat()


def fail(msg):
    print(f"::error::{msg}")
    sys.exit(1)


def load_boards():
    """Seed companies.yml + weekly-discovered boards.json -> {(ats, slug): name}."""
    boards = {}
    found = ROOT / "boards.json"
    if found.exists():
        for ats, slugs in json.loads(found.read_text()).items():
            if ats in fetch.FETCHERS:
                for s in slugs:
                    boards[(ats, s)] = s.replace("-", " ").replace("_", " ").title()
    for ats, rows in (yaml.safe_load((ROOT / "companies.yml").read_text()) or {}).items():
        if ats not in fetch.FETCHERS:
            continue
        for r in rows or []:
            boards[(ats, r["slug"])] = r["name"]
    return boards


def load_sitemap_entries():
    return (yaml.safe_load((ROOT / "companies.yml").read_text()) or {}).get("sitemap") or []


def empty_sitemaps(stats, max_share=0.30):
    """Sitemap sources that listed zero job URLs (e.g. the employer's host is down).
    -> (names, fatal message or None). One dead host is skipped with a warning so the other
    sources still publish; more than max_share of the sources dead means our own side is broken, so fail."""
    names = [st["employer"] for st in stats if st["urls"] == 0]
    if stats and len(names) / len(stats) > max_share:
        return names, f"{len(names)} of {len(stats)} sitemap sources listed zero job URLs (>{int(max_share * 100)}%): {', '.join(names)}"
    return names, None


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def norm_url(u):
    return re.sub(r"[?#].*$", "", (u or "").lower()).rstrip("/")


def previous_added():
    """first-seen dates from the live site, so 'New' badges survive between runs."""
    try:
        with urllib.request.urlopen(urllib.request.Request(PREV_URL, headers={"User-Agent": fetch.UA}), timeout=30) as r:
            return {j["id"]: j["added"] for j in json.load(r)["jobs"]}
    except Exception as e:
        print(f"no previous jobs.json ({e!r}); treating all jobs as first seen today")
        return {}


def main():
    kw = score.load_keywords()
    boards = load_boards()
    raw, errors, per_ats = [], [], {}

    def pull(item):
        (ats, slug), name = item
        try:
            return ats, fetch.FETCHERS[ats](slug, name), None
        except Exception as e:
            return ats, [], f"{ats}/{slug}: {e}"

    with cf.ThreadPoolExecutor(6) as ex:
        for ats, jobs, err in ex.map(pull, boards.items()):
            per_ats[ats] = per_ats.get(ats, 0) + len(jobs)
            raw += jobs
            if err:
                errors.append(err)
    print(f"boards: {len(boards)} ({len(errors)} errored); jobs by source: {per_ats}")
    for e in errors[:20]:
        print("  board error:", e)
    if boards and len(errors) / len(boards) > 0.30:
        fail(f"{len(errors)} of {len(boards)} boards errored (>30%)")
    for ats in {a for a, _ in boards}:
        if per_ats.get(ats, 0) == 0:
            fail(f"source {ats} returned zero jobs")

    if fetch.usajobs_configured():
        try:
            us = fetch.fetch_usajobs()
        except Exception as e:
            fail(f"usajobs failed: {e}")
        print(f"usajobs: {len(us)} jobs")
        if not us:
            fail("usajobs returned zero jobs")
        raw += us
    else:
        print("usajobs: SKIPPED (USAJOBS_EMAIL / USAJOBS_API_KEY secrets are not set)")

    sm_stats = []
    sm_entries = load_sitemap_entries()
    if sm_entries:
        sm_jobs, sm_stats, sm_drops, stopped = sitemap_jobs.fetch_all(sm_entries)
        for st in sm_stats:
            print(f"sitemap [{st['employer']}]: {st['urls']} job URLs, {st['fetched']} fetched, {st['cached']} cached, "
                  f"{st['gone']} gone, {st['errors']} errors, {st['no_posting']} without JobPosting"
                  + ("".join(f"\n  note: {n}" for n in st["notes"])))
        for host, why in stopped.items():
            print(f"sitemap: host stopped {host}: {why}")
        for d in sm_drops:
            print("  sitemap dropped:", d)
        attempted = sum(st["urls"] + (1 if st["urls"] == 0 and st["errors"] else 0) - st["gone"] for st in sm_stats)
        errs = sum(st["errors"] for st in sm_stats)
        if attempted and errs / attempted > 0.30:
            fail(f"sitemap source: {errs} of {attempted} pages errored (>30%)")
        empty, too_many = empty_sitemaps(sm_stats)
        if too_many:
            fail(too_many)
        for st in sm_stats:
            if st["urls"] == 0:
                print(f"::warning::sitemap source {st['employer']} listed zero job URLs, skipped this run "
                      f"({'; '.join(st['notes']) or 'empty sitemap'})")
        if not sm_jobs:
            fail("sitemap source returned zero jobs")
        print(f"sitemap: {len(sm_jobs)} usable postings")
        raw += sm_jobs

    mission = {r["name"] for rows in (yaml.safe_load((ROOT / "companies.yml").read_text()) or {}).values()
               for r in rows or [] if isinstance(r, dict) and r.get("mission")}
    for j in raw:
        j["mission"] = j.get("company") in mission

    today = date.today()
    cutoff = age_cutoff(today)
    prev = previous_added()
    reasons, kept = {}, []
    usa_dropped = []
    for j in raw:
        if not j["url"] or not j["title"]:
            continue
        if (j["posted"] or today.isoformat()) < cutoff:
            reasons["too old"] = reasons.get("too old", 0) + 1
            continue
        ok, res = score.evaluate(j, kw)
        if not ok:
            if j["ats"] == "usajobs":
                usa_dropped.append(f'{res["reason"][:30]} | {j["title"][:60]} | {j["loc"][:40]} | remote={j["remote"]}')
            reasons[res["reason"].split(";")[0][:28]] = reasons.get(res["reason"].split(";")[0][:28], 0) + 1
            continue
        loc = j["loc"]
        if res["area"]["remote"] and not res["area"]["zone"]:
            loc = "Remote (US)"
        else:
            loc = loc.replace("Washington, District of Columbia", "Washington, DC").replace(", United States", "")
        if len(loc) > 70 and loc != "Remote (US)":
            loc = loc[:67].rsplit(" ", 1)[0] + "…"
        text = res.pop("text")
        excerpt = "\n".join(text.split("\n")[:40])[:1800]
        jid = norm_url(j["url"])
        kept.append(dict(
            id=re.sub(r"[^a-z0-9]+", "-", jid.split("://")[-1])[-80:], title=j["title"].strip(),
            company=j["company"], loc=loc, remote=res["area"]["remote"], zone=res["area"]["zone"],
            pay=j["pay"], posted=j["posted"] or today.isoformat(), type=res["type"], url=j["url"],
            score=res["score"], tags=res["tags"], excerpt=excerpt, debug=res["debug"], _src=j["ats"],
            _pass=j.get("pass")))
        if j["ats"] == "sitemap":
            kept[-1]["_desc_only"] = not res["debug"]["title_hits"]

    # de-duplicate: same apply URL, or same company+title+location
    kept.sort(key=lambda j: -j["score"])
    seen_url, seen_key, jobs = set(), set(), []
    for j in kept:
        k = (norm(j["company"]), norm(j["title"]), norm(j["loc"]))
        u = norm_url(j["url"])
        if u in seen_url or k in seen_key:
            reasons["duplicate"] = reasons.get("duplicate", 0) + 1
            continue
        seen_url.add(u)
        seen_key.add(k)
        j["added"] = prev.get(j["id"], today.isoformat())
        jobs.append(j)
    jobs.sort(key=lambda j: (j["posted"], j["score"]), reverse=True)

    for line in usa_dropped[:40]:
        print("  usajobs dropped:", line)
    print(f"dropped: {dict(sorted(reasons.items(), key=lambda kv: -kv[1]))}")
    print(f"kept {len(jobs)} jobs: " + str({s: sum(1 for j in jobs if j['_src'] == s) for s in {j['_src'] for j in jobs}}))
    if not jobs:
        fail("no jobs survived filtering")
    pulled_by_pass = {}
    for j in raw:
        if j.get("pass"):
            pulled_by_pass[j["pass"]] = pulled_by_pass.get(j["pass"], 0) + 1
    for p in sorted(pulled_by_pass):
        print(f"usajobs pass {p}: pulled {pulled_by_pass[p]} unique, kept {sum(1 for j in jobs if j['_pass'] == p)}")
    for st in sm_stats:
        got = [j for j in jobs if j["_src"] == "sitemap" and j["company"] == st["employer"]]
        print(f"sitemap kept [{st['employer']}]: pulled {st['urls'] - st['gone'] - st['errors']} postings, kept {len(got)}")
        for j in got:
            print(f"  sitemap job: {j['title']} | {j['company']} | {j['loc']}" + ("  [description-only]" if j.get("_desc_only") else ""))
    for j in jobs:
        j.pop("_src")
        j.pop("_pass")
        j.pop("_desc_only", None)
    out = ROOT / "site" / "jobs.json"
    out.write_text(json.dumps({"generated": datetime.now(timezone.utc).isoformat(timespec="minutes"),
                               "count": len(jobs), "jobs": jobs}, separators=(",", ":"), ensure_ascii=False))
    print(f"wrote {out} ({out.stat().st_size // 1024} KB)")
    build_places.main()


if __name__ == "__main__":
    main()
