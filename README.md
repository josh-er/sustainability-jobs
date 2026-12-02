# Sustainability Jobs

A free, one-page job board for one person: sustainability, ESG, climate/carbon and
sustainability-focused supply chain jobs in the DC area or remote in the US. She finds a job
here and applies by hand on the company's own page. The site never applies for her.

No server, no database, no AI calls, no cost. Once a day a GitHub Action pulls public job
feeds, scores them with plain rules, writes `jobs.json`, and publishes the site on GitHub Pages.

## One-time setup (Josh)
1. **Settings → Pages → Source: GitHub Actions.**
2. **Settings → Secrets and variables → Actions:** add `USAJOBS_EMAIL` (the email registered with
   USAJobs) and `USAJOBS_API_KEY`. Without them the federal source is skipped and the run log says so.
3. **Actions → Daily jobs update → Run workflow** for the first build. The site is then at
   `https://josh-er.github.io/sustainability-jobs/`.

## Where jobs come from
- Public job-board feeds from Greenhouse, Lever and Ashby (no scraping).
- The USAJobs API, once a day, by occupational series: environmental / natural-resource series
  (0028, 0029, 0401, 0408, 0460, 0457, 1301) for the DC area and remote, plus the general program
  series 0343 and 0301 combined with sustainability, environmental, climate and energy keywords.
  Edit the lists at the top of `scripts/fetch.py` to change them.
- `companies.yml`: employers you add by hand, plus a `sitemap:` section for employers with no job-board feed
  (ICF, The Nature Conservancy, Dewberry, NRDC, Cadmus Group). For those, `scripts/sitemap_jobs.py` reads the
  employer's public sitemap and the schema.org JobPosting data on each job page: 1 request per second per host,
  robots.txt honored, a host is stopped at its first HTTP 429, pages cached by URL + lastmod and re-fetched weekly.
  The first run takes about 20 minutes; later runs fetch only new or changed pages. To add an employer, add one
  line with its `name`, `sitemap` URL (listed in its robots.txt) and a `job_url` regex that matches job pages only.
- `boards.json`: boards found automatically. Every Sunday the **Weekly board discovery** workflow
  crawls community-maintained lists of public board names, keeps boards that have at least one
  matching job, and commits the result. You never edit this file.

"More places to look" (`site/places.html`, linked from the header): a static list of employers the pipeline
cannot read (Workday, NEOGOV, own sites...), each linking to its careers page. The list is `employers_manual.yml`;
`scripts/build_places.py` builds the page on every run and hides any employer whose name is in `companies.yml`.
No scoring, no filters.

Jobs posted more than 180 days ago are dropped (`MAX_AGE_DAYS` in `scripts/run.py`). The USAJobs query itself
is limited to the last 60 days, which is the most its API allows.

Not used: LinkedIn, Indeed, Workday (they forbid automated access or have no public feed).

## Add a company
Open `companies.yml` and add one line under the right system. The slug is the last part of the
company's careers-page address:

| Careers page looks like | Put under |
|---|---|
| `boards.greenhouse.io/acme` or `job-boards.greenhouse.io/acme` | `greenhouse` → `slug: acme` |
| `jobs.lever.co/acme` | `lever` |
| `jobs.ashbyhq.com/acme` | `ashby` |

```yaml
greenhouse:
  - {slug: acme, name: Acme Corp}
```
Commit it; the next daily run picks it up. Companies on other systems (Workday, iCIMs, their
own site) cannot be added.

## Edit keywords and rules
Everything is in `keywords.yml`, with comments: title terms, description terms, supply-chain
phrases, levels to drop (director, VP...), project/program titles (shown only with a
sustainability term in the title), max years of experience, false-match exclusions (engineer,
attorney, vehicle-inspection roles), licenses, boilerplate phrases and the location-zone patterns (Washington DC, Arlington and Alexandria only; other Virginia and Maryland jobs are hidden, US-wide
remote jobs stay). No code changes needed.
Use `?debug=1` on the site (e.g. `.../sustainability-jobs/?debug=1`) to see each job's score breakdown.

Rule tests: `python scripts/test_score.py` (run it after editing `keywords.yml`); sitemap source tests: `python scripts/test_sitemap.py`.

To try a change before committing:
```
pip install -r requirements.txt
python scripts/run.py        # writes site/jobs.json, prints what was dropped and why
cd site && python -m http.server   # open http://localhost:8000
```

## When a daily run fails
GitHub emails you. Open the link → click the failed step **Pull, score, write site/jobs.json** and
read the red `Error:` line. The run **fails on purpose** when:
- `N of M boards errored (>30%)`: a job-board system is down or blocking. Wait a day and re-run;
  look at the `board error:` lines above for the cause.
- `source X returned zero jobs`: that system's feed changed or is down.
- `usajobs failed` / `usajobs returned zero jobs`: check both secrets. The log prints the raw field
  names USAJobs returned (`usajobs: raw fields:`) so you can spot a format change.
- `sitemap source: N of M pages errored (>30%)` or `sitemap source X listed zero job URLs`: an employer's site is down
  or blocking (a 429 stops that host for the run; the log says `sitemap: host stopped`). Re-run later; the cache keeps what was fetched.
- `no jobs survived filtering`: the rules are too tight or a feed broke.

A failed run leaves yesterday's site online. Re-run from **Actions → Daily jobs update → Run workflow**.
The log also lists how many jobs each rule dropped (`dropped: {...}`), which helps when tuning.

## Files
`scripts/fetch.py` pulls feeds · `scripts/score.py` rules · `scripts/run.py` daily build ·
`scripts/discover.py` weekly discovery · `site/` the page (`index.html`, `style.css`, `app.js`).
