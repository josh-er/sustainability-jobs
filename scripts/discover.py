"""Weekly: crawl community-maintained lists of public board names; keep boards that have at
least one matching job; write boards.json. Retests the full list every time."""
import concurrent.futures as cf
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch  # noqa: E402
import score  # noqa: E402

LISTS = "https://raw.githubusercontent.com/Feashliaa/job-board-aggregator/main/data/{}_companies.json"


def main():
    kw = score.load_keywords()
    work = []
    for ats in fetch.FETCHERS:
        names = fetch.get_json(LISTS.format(ats), ttl=6 * 24 * 3600)
        if len(names) < 100:
            print(f"::error::discovery list for {ats} looks wrong ({len(names)} names)")
            sys.exit(1)
        print(f"{ats}: {len(names)} candidate boards")
        work += [(ats, n) for n in names]

    def test(item):
        ats, slug = item
        try:
            if ats == "greenhouse":
                jobs = fetch.fetch_greenhouse(slug, slug, content=False)  # titles only: light
            else:
                jobs = fetch.FETCHERS[ats](slug, slug)
        except (fetch.NotFound, RuntimeError):
            return item, False
        return item, any(score.evaluate(j, kw)[0] for j in jobs if j["url"])

    found = {ats: [] for ats in fetch.FETCHERS}
    with cf.ThreadPoolExecutor(10) as ex:
        for i, (item, ok) in enumerate(ex.map(test, work), 1):
            if ok:
                found[item[0]].append(item[1])
            if i % 1000 == 0:
                print(f"  tested {i}/{len(work)}; matching boards so far: {sum(map(len, found.values()))}", flush=True)
    for v in found.values():
        v.sort()
    print({k: len(v) for k, v in found.items()})
    (fetch.ROOT / "boards.json").write_text(json.dumps({"updated": date.today().isoformat(), **found}, indent=1))


if __name__ == "__main__":
    main()
