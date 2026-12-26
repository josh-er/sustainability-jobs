# Progress (read this first)

Free one-page sustainability job board for one person (DC area + remote US). A GitHub Action pulls
public feeds daily, scores jobs with plain rules (no AI), writes `site/jobs.json`, and publishes to GitHub
Pages. Owner: Josh (josh-er). Public repo: https://github.com/josh-er/sustainability-jobs
How things work and how to operate them: `README.md`. All tuning: `keywords.yml`. Boards: `companies.yml`
(hand-added) and `boards.json` (weekly discovery, do not edit).

## 0. Her preferences and the 2026-12-06 decision (read before changing rules)
- She wants **salaried roles, not hourly**, and ideally **permanent**. **Temporary roles stay visible** (no rule hides them).
- She prefers **broad roles over a single narrow focus**.
- Decision 2026-12-06, in this order, each committed: (1) titles with **senior** or **sr** (whole words) are dropped for all sources; no exemptions (changed
  2026-12-06: "Senior Product Manager" and "Senior Technical Lead" are hidden too; "Product Manager, Utilities - Sustainability" still shows); (2) titles with **intern, interns, internship** are hidden for all sources, and
  both words are removed from `mission_level_words` (fellow and fellowship stay); (3) **hourly pay is hidden** (pay field ending in /hr built from
  JSON-LD unitText HOUR, USAJobs RateIntervalCode PH, Lever/Ashby interval, Greenhouse amounts under $1,000; plus "$N per hour", "/hr", "hourly" in the
  description text for Greenhouse, Lever and Ashby only; jobs with no pay data stay); (5) **`mission_no_title_term` is ON**. No other exclusions added.
- Her ratings of the 11 dry-run jobs (2026-12-05 list):
  - **Yes:** NRDC Executive Assistant; TNC Executive Assistant, Finance and Operations; NRDC Portfolio Management Coordinator; Sol Systems Real Estate Specialist.
  - **Already applied:** TNC Gift Planning Development Coordinator.
  - **Yes to the job type, no to the company:** Bezos Earth Fund Program Associate, AI Team.
  - **No:** Sierra Club Outdoors for All Intern (hourly, not permanent); NRDC Tribal Engagement Fellow (too narrow a focus).
  - **Not qualified:** Sol Systems Senior Associate FP&A; Arcadia Senior / Lead Analyst, Customer Insights; Arcadia Senior Analyst / Manager, APM Modeling.
  - Reading: admin, coordinator and specialist roles at mission employers are wanted; mission employers' roles are worth showing, but narrow-focus fellowships are not.

## 1. Current state (as of 2026-12-05; the rule changes in section 0 are newer)
- Live site: https://josh-er.github.io/sustainability-jobs/ (more places to look: .../places.html, 206 employers in 5 collapsible groups, incl. 123 Corporations).
- Jobs shown: **18** at the 2026-12-02 run (the live site showed 17 on 2026-12-05) (run 46816826736, hand-started 2026-12-02, success, 38 minutes: L'Oreal's first crawl fetched 1,493 pages, later runs use the cache). Source mix: Greenhouse 7, Lever 4, Ashby 3, USAJobs 3, sitemap 1 (ICF).
  Versus the previous live list (25): 2 new (Department of Energy Environmental Protection Specialist, Washington DC; Jobgether Sr. Manager, Enterprise Strategy - Sustainability Planning), 9 gone (6 by the new coach/zone rules, the rest expired or aged out). The 15 corporate sitemap sources plus 11 new boards kept 0 jobs.
- Pulled by that run: Greenhouse 1,350, Lever 3,841, Ashby 283, USAJobs 44 (pass A 29, pass B 15), sitemap 970
  (ICF 344, TNC 73, Dewberry 519, NRDC 22, Cadmus 19). 40 feed boards, 0 errored.
- Scheduled runs: the weekly discovery ran on its own schedule on 2026-11-29 (17:10 UTC, about 8.5 hours late) and
  succeeded. The first scheduled *daily* run (10:17 UTC) is still unobserved: it did not fire on 2026-11-29. Check the Actions tab on 2026-11-30.
- **"Ready-made searches" on the places page (2026-12-02):** links for LinkedIn, Indeed, Idealist, Climatebase, USAJobs (sustainability analyst and
  ESG analyst; Washington DC and remote). **Tested by the user and all working, including the location and remote filters** (reported 2026-12-05).
  The "untested" labels are removed from the page.
- **Mission-employer rule, built 2026-12-05, turned ON 2026-12-06 (see section 0; this paragraph describes it as built; commits bd31a55, 306c094, 4afcf51):** 25 employers in `companies.yml` are tagged
  `mission: true` (22 feed boards: Greenpeace USA, Sunnova, EnergyHub, CarbonChain, Winrock, American Clean Power, Evergreen Action, Sol Systems, Climate
  Imperative, Bezos Earth Fund, Arcadia, Sierra Club, Hannon Armstrong, Cascade Climate, Pacific Environment, Watershed, Sweep, Isometric, Sylvera, Aurora Solar,
  Generate Capital, Dandelion; 3 sitemap: TNC, NRDC, Normative). Boards found by weekly discovery (`boards.json`) are not tagged. Setting
  `mission_no_title_term: false` in `keywords.yml`; when true, a tagged employer's job needs no title or description term if the title has a word from
  `mission_level_words` (coordinator, assistant, associate, analyst, specialist, fellow, fellowship, intern, internship). Location, experience, age, license and
  exclusion rules, the project/program title rule and the supply-chain rule still apply. `run.py` sets `job["mission"]`; `score.py` reads it.
  Dry run: `python scripts/dry_run_mission.py` (tagged employers only, cached feeds, writes nothing). Latest result: 257 jobs pulled, **would add 11**
  (NRDC Executive Assistant, Portfolio Management Coordinator, Tribal Engagement Fellow; TNC Gift Planning Development Coordinator, Executive Assistant;
  Sol Systems Real Estate Specialist, Senior Associate FP&A; Bezos Earth Fund Program Associate; Sierra Club Outdoors for All Intern; Arcadia two analyst roles).
  Weak spots: Executive Assistant roles pass on "assistant". 
- **"counsel" is now an excluded title word** (2026-12-05; was passing, e.g. NRDC Associate General Counsel). Tests: `test_score.py` 101 after the 2026-12-06 rules.
- **Location audit (2026-12-05): no bug.** The NRDC Associate General Counsel job listed Washington, DC among several cities (a zone location among others stays). Live site
  (17 jobs) and the dry-run list have no job outside DC, Arlington, Alexandria or US-wide remote.
- Workflow timeout raised to 60 minutes (L'Oreal's first crawl is about 1,494 requests at 1 per second, about 25 minutes on its own).
- **Corporations census, local and NOT pushed (2026-12-02):** 148 employers (Appendix C). Added to feeds: Greenhouse 9, Ashby 2, Lever 0.
  Added to the sitemap source: 14 (Unilever, P&G us/en, Conagra, Oatly, Mars us/en, KDP, PVH us/en, BlackRock, State Street, Freddie Mac, Moody's,
  Mastercard, Greystar, Normative/Greenly). 123 on the places page under "Corporations". A local full run found 0 kept jobs from any of them
  (location rule, level, engineer/sales titles); some Radancy sites (Moody's, Greystar) give no location in JSON-LD, so those postings are logged as
  "location unknown" and hidden. L'Oreal (1,494 URLs) was added later by the user's decision. Not added, over 1,000 job URLs: Chipotle 8,372; Citi 3,019; Capital One 1,917;
  Marriott 29,174; Cisco 1,355 (the user said not to add them).
- Pushed 2026-12-02 (all local work): the 180-day age limit (commits raising 60 -> 120 -> 180 days),
  plus this file. At 120 days it added 2 jobs (Winrock International Technical Lead, Sustainability Services, Remote (US), posted 2026-09-16;
  Entrata Product Manager, Utilities - Sustainability, Remote (US), posted 2026-09-14). Push needs the user's approval.
- Secrets `USAJOBS_EMAIL` and `USAJOBS_API_KEY` are set in the repo. Pushes are scanned for secrets: do not commit raw
  third-party pages without checking (two ICF fixtures held a public Mapbox token; it is redacted).
- Local runs: `pip install -r requirements.txt`; `python scripts/run.py` (skips USAJobs without the env vars);
  tests: `python scripts/test_score.py` (101: rules, senior, intern, hourly, age limit, mission rule) and `python scripts/test_sitemap.py` (43). Both must pass.
  macOS python.org builds need `SSL_CERT_FILE=/etc/ssl/cert.pem`.

## 2. Done
- **Stage 1, data pull** (`scripts/fetch.py`): Greenhouse, Lever, Ashby public feeds (field names verified live),
  on-disk cache, rate limit per host, real User-Agent. Weekly discovery (`scripts/discover.py`) crawls community
  lists of board names (Feashliaa/job-board-aggregator) and keeps boards with a matching job.
- **Stage 2, scoring** (`scripts/score.py`, `keywords.yml`): title terms count most, capped description terms with
  boilerplate removal, supply-chain rule, level rule, 5-year experience cap, license and false-match exclusions,
  DC commute-zone location rule, dedupe by apply URL or company+title+location, 180-day age limit (was 60).
- **Stage 3, site** (`site/`): one page, filter bar + list + sticky detail pane on desktop, full-screen detail on
  phone, infinite scroll (20 at a time), New badge, hide job/company, arrow keys + Enter, `?debug=1`. Tested in Chrome
  at desktop and 390px width, 0 console errors.
- **Rule changes from the user's review of the first 24 jobs:** Maryland is out of the zone (a Maryland-only job is
  hidden; DC/Virginia locations or US-wide remote stay; remote limited to Maryland is hidden); no title containing
  "engineer"/"engineering" or "attorney"; no vehicle-inspection roles (automotive, vehicle inspection, motor vehicle,
  mechanic, emissions inspector, vehicle inspector; matched in the title only, so "emissions" still counts elsewhere).
  One test per rule in `scripts/test_score.py`.
- **Project/program title rule:** project manager, program manager, project coordinator, program coordinator and
  program analyst titles are shown only if the title also has a strong sustainability term. No ranking boost.
- **USAJobs by occupational series** (once a day, 23h cache, 500 per page, all pages, de-duplicated by PositionURI,
  drop logging kept): pass A = series 0028, 0029, 0401, 0408, 0460, 0457, 1301 for the DC area (LocationName + Radius 40)
  and remote; pass B = series 0343 and 0301, each with the keywords sustainability, environmental, climate, energy.
  Verified in the live run: the response fields match the code. Series 0028 returned only 1 listing in that run
  (supply limit vs query problem not yet separated, see section 4).
- **companies.yml: 28 confirmed boards** (15 Greenhouse, 6 Lever, 7 Ashby), each confirmed by a live request that
  identified the employer. The old `rti` slug was removed: it is Real-Time Innovations, not RTI International.
- **Census of 115 employers** with careers URL and hiring system (Appendix A).
- **Sitemap + JSON-LD source, DONE and live** (`scripts/sitemap_jobs.py`, `sitemap:` section of `companies.yml`): ICF, The Nature
  Conservancy, Dewberry, NRDC, Cadmus Group. 1 request per second per host, robots.txt, host stopped on first 429, pages cached
  by URL + lastmod in `.cache-sitemap` (own Actions cache, saved even on failure, weekly refetch staggered 4-7 days), joins the failure
  rule (zero jobs, or over 30 percent page errors). 42+ tests with 10 real fixtures. First CI crawl took about 9 minutes. Only ICF
  produced a kept job (a description-only summer intern). Why the others show nothing: location (Richmond, New York, Parsippany...),
  level, experience, the engineer rule, and the age limit (two Dewberry Fairfax jobs posted 2026-07-28 were 124 days old, so 180 days now keeps them). 7 NRDC postings have no usable location and are hidden and logged. TNC: only the `/us/en` sitemap is read;
  six other country sitemaps list different (non-US) jobs. Not added: Exelon, General Dynamics, WWF.
- **"More places to look" page, DONE and live** (`employers_manual.yml`, 83 employers, `scripts/build_places.py` -> `site/places.html`,
  linked from the header; groups: Workday, city and county governments, universities and utilities, other; weak census evidence shown as "System unknown").

## Recall test result (2026-12-01, 11 jobs the user found by hand; none in jobs.json)
Systems come from the URL domain only (no fetches). "Rules" = would our rules show it if we could pull it (title + location only; description unknown unless noted).
| # | Job | Employer list | System | Rules |
|---|---|---|---|---|
| 1 | TNC Gift Planning Development Coordinator | crawl list (sitemap) | Phenom | Pulled (Arlington VA, 2026-11-24) and dropped: no title term, description has 1 term ("conservation"), needs 2 |
| 2 | ACEEE Program Assistant | places page (unknown) | own WordPress site | Unknown: no title term, needs 3 description terms |
| 3 | HowGood Event Coordinator/EA | neither | LinkedIn only | Unknown: no title term, needs 3 description terms |
| 4 | Environ Sustainability Analyst | neither | LinkedIn only | Shown (title term, level word); location unknown |
| 5 | WWF Specialist, Private Sector Engagement | places page (listed as iCIMS, wrong) | SmartRecruiters | Unknown: no title term, needs 3 description terms |
| 6 | Keybridge Research Assistant | neither | BambooHR | Unknown: no title term, needs 3 description terms |
| 7 | Guidehouse Energy Efficiency Consultant, Arlington | places page (Workday) | Workday | Shown (title term, Arlington) |
| 8 | Drop Mobility Growth Coordinator | neither | Notion page | Unknown: no title term; location unknown |
| 9 | Gensler Sustainability/LEED Specialist - Junior | neither | not identified (talent.gensler.com) | Shown if DC/Arlington/Alexandria or US remote |
| 10 | DC DOEE Program Analyst | places page (unknown) | foodimpactcareers.com (third-party board) | Dropped: program-analyst title rule (no sustainability term in title) |
| 11 | Nestle Sustainable Sourcing Associate, Arlington | neither | URL shape of Radancy/TalentBrew (unconfirmed) | Shown (title term, Arlington) |
Counts: employer not pulled at all 10 (on places page 4, on neither list 6); pulled but dropped by a rule 1 (TNC);
would be dropped by a rule even if pulled 2 (TNC, DOEE); would show if pulled 4 (Environ, Guidehouse, Gensler, 4, 7, 9, 11);
undecidable without the description 5 (2, 3, 5, 6, 8; all lack a strong title term).

## Funnel: 14 corporate sitemap sources (2026-12-02, from the page cache, same rules as the pipeline)
Pulled = usable JobPosting pages. Unknown location and too old are counted first and removed. Strong title = a `title_strong` term in the title.
The reason columns count strong-title jobs by the first rule that dropped them. Shown = kept by the rules (any path). Totals: pulled 4,006; unknown
location 38; too old 22; strong title 15; dropped by location 13, level 2, experience 0, exclusions 0; shown 0.

| Employer | Pulled | Unknown loc | Too old | Strong title | Location | Level | Exp. | Excl. | Shown |
|---|---|---|---|---|---|---|---|---|---|
| Unilever | 275 | 3 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| Procter & Gamble | 208 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Conagra Brands | 206 | 0 | 0 | 5 | 5 | 0 | 0 | 0 | 0 |
| Oatly | 23 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| Mars | 420 | 0 | 0 | 2 | 1 | 1 | 0 | 0 | 0 |
| Keurig Dr Pepper | 720 | 0 | 9 | 3 | 3 | 0 | 0 | 0 | 0 |
| PVH | 521 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| BlackRock | 246 | 1 | 1 | 2 | 1 | 1 | 0 | 0 | 0 |
| State Street | 360 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Freddie Mac | 60 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Moody's | 318 | 16 | 9 | 2 | 2 | 0 | 0 | 0 | 0 |
| Mastercard | 131 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Greystar | 500 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Normative (Greenly) | 18 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |

All 15 strong-title jobs dropped (location unless noted): Conagra EHS Specialist, Council Bluffs IA; Conagra EHS Manager, Quincy MI; Conagra Senior
Environmental Specialist Wastewater, 9 non-zone plants; Conagra EHS Manager (Food Manufacturing), Oakdale CA; Conagra EHS Manager, Denver/Aurora CO;
Mars VP Enterprise Technology ... Sustainability, Chicago (level: VP); Mars Assistant General Counsel, Sustainability Human Rights..., McLean VA and
Chicago; KDP Summer 2027 Intern EHS, Aspers; KDP EHS Specialist, Essex; KDP Winter 2027 Co-op EHS, Columbus; BlackRock Analyst, Sustainable Investing
Research, Budapest; BlackRock VP, Corporate Sustainability Reporting, Edinburgh (level: VP); Moody's AVP-Sustainable Finance Assessments, Tokyo;
Moody's Analyst - Sustainable Finance Assessments, Stockholm; Normative Climate Data Analyst Intern, Paris. None is in DC, Arlington or Alexandria.

## SmartRecruiters public posting API check (2026-12-02, read only, no connector code)
- Documented: yes. developers.smartrecruiters.com "Posting API" lists `GET https://api.smartrecruiters.com/v1/companies/{companyIdentifier}/postings`
  (query: q, limit, offset, country, region, city, department, language) and `/postings/{id}`; the docs example is a plain curl with no token, and the
  request worked with no auth. The docs frame it as a way for a company's own customers to build their career sites; they publish no separate API terms
  (the only "Terms" page is about assessment pricing; smartrecruiters.com/legal/api-terms is 404). The website terms of use cover the candidate portal and
  forbid "automatic means to access content or data from other users"; whether that reaches this endpoint is unresolved.
- robots.txt on api.smartrecruiters.com: `User-agent: LinkedInBot` allows `/v1/companies/`; `User-agent: *` is `Disallow: /`. So our bot is disallowed.
  Mistake on my side: I read robots.txt in the same command as the two requests, so both requests were made before I had looked at it.
- Rate limits (docs): most endpoints 10 requests per second and 8 concurrent per API credential; headers X-RateLimit-Limit/Remaining and
  X-RateLimit-Concurrent-*; 429 on excess. The two live responses carried none of these headers.
- WWF (`WorldWildlifeFundInc1`): HTTP 200, totalFound 49. Fields per posting: id, name, uuid, jobAdId, defaultJobAd, refNumber, company{identifier,name},
  releasedDate, location{city,country,remote,hybrid,hybridDescription,fullLocation}, industry, department, function, typeOfEmployment, experienceLevel,
  customField, visibility, ref (link to the full posting) and language. The list has no job description.
- Ramboll (`Ramboll`): HTTP 200, totalFound 0. The company identifier is probably different; not retried (one request each).
- Census employers on SmartRecruiters: 3 (WWF, Ramboll, Ecovadis).
- Decision needed from the user: robots.txt says no for our bot, so a connector would break our robots rule. Not built.

## 3. Decisions (do not re-litigate without new information)
- **Age limit is 180 days** (was 60, then 120). Why: two well-matched Dewberry jobs (Environmental Scientist II and III, Fairfax, VA)
  were 124 days old and still open; employers on sitemap and feed sources often leave jobs up for months. USAJobs stays at `DatePosted=60`, the most its API allows.
- **Workable: skipped.** Only 2 of 115 employers use it (Carbon180, Union of Concerned Scientists). It is one giant
  all-customers feed (https://www.workable.com/boards/workable.xml, gzip only, no filtering, one request per hour),
  public and documented for programmatic use, but it does not fit the board-by-board design and is not worth it for 2 employers.
- **Workday: not pulled.** 8 of 11 tenants returned HTTP 429 (7 on robots.txt itself, 1 mid-run), and Workday's Online
  Terms (workday.com/en-us/legal/site-terms.html) prohibit "data mining, robots or similar data gathering or extraction
  methods designed to scrape or extract data from our Sites" and ignoring robots.txt. Whether customer-hosted careers
  tenants count as "our Sites" is unresolved. (The public JSON endpoint `POST /wday/cxs/<tenant>/<site>/jobs` did work on 3 tenants.)
- **NEOGOV: not pulled.** governmentjobs.com/robots.txt says `Disallow: /` for all agents (Fairfax County, Fairfax Water,
  Alexandria, Loudoun and Prince William are all on it).
- **The 100-job target was a guess and is not a goal.** The real supply of matching jobs on pullable systems is small:
  of about 255k jobs on about 9k live Greenhouse/Lever/Ashby boards, 582 had a strong title term and 36 survived the location rule.
- **Accuracy was approved by the user on the first 24 jobs.** Changes must add sources or allowed titles, not replace
  those jobs (guard check: compare the new jobs.json to Appendix B; only jobs excluded by the user's later rules may disappear).
- No LinkedIn, Indeed or Workday. Public, automated-access-friendly sources only. No tracker, saved list, accounts or digest.

## 4. In progress or not started (exact state of each)
- **Recall test: NOT STARTED. This is the next action.** The user finds 10 jobs she would apply to (anywhere), then we check each
  against `jobs.json` and, for each miss, record why (source not covered, rule dropped it, too old, or location). The result
  decides which sources and rules to widen.
- **Optional USAJobs probe for series 0028: NOT RUN.** The script is gone (rewrite about 30 lines). It queries 0028, 0401 and 1301 three
  ways (no location filter, DC area, remote), with and without `DatePosted=60`, printing parameters and counts, to tell a supply limit from
  a query problem. Needs `USAJOBS_EMAIL` and `USAJOBS_API_KEY` in a normal terminal.
- **Oracle HCM job API test (Arlington County, WMATA, Abt): NOT RUN.** Candidate pages are JavaScript-only with no robots.txt, sitemaps or
  JSON-LD. Oracle Candidate Experience sites normally have a public REST API; unverified. Test one request each (robots first, 1 per second).
- **More sitemap employers: NOT STARTED.** Exelon/Pepco (91 URLs), General Dynamics (8 URLs, 0 hits), World Wildlife Fund (1 URL listed,
  JSON-LD unverified). Adding one is a config line if its pages carry JobPosting JSON-LD.
- **Calibration with the user: NOT STARTED.** Random sample of 50 jobs, label relevant or not, target 80 percent relevant, then tune
  `keywords.yml`. With 19 jobs the sample is everything, so wait for wider coverage.

## 5. Known issues
- **Page header shows "Updated <date>"** (2026-12-25), read from `generated` in `jobs.json`, shown in the viewer's local date. Checked at desktop width and in a 390px frame.
- **2026-12-17 to 2026-12-25: Daily jobs update failed 9 times in a row** (scheduled; last good publish 2026-12-16 20:22 UTC, 25 jobs).
  Cause: Dewberry, NRDC and Cadmus are iCIMS portals (`careers-<name>.icims.com`). Their hosts first returned HTTP 520, then 504, then stopped
  resolving in DNS (CNAME chain ends at `dist-sdl-prd.cloud.icims.tools` with no address; same on 8.8.8.8 and 1.1.1.1; the employers' own sites still link to these hosts).
  `run.py` failed the whole publish on the first sitemap source with zero URLs. Not caused by commits, boards.json, or secrets (the weekly discovery runs of
  2026-12-14 and 12-20 only changed boards.json; the weekly run of 12-20 succeeded and is a different workflow).
  Fix (2026-12-25): one empty sitemap source now logs a `::warning::` and is skipped; the run fails only if more than 30% of sitemap sources are empty
  (`run.empty_sitemaps`, 5 tests in `scripts/test_score.py`). Hand run 51866941295 succeeded: 20 jobs live (was 25; the 2 NRDC jobs and any Cadmus/Dewberry jobs are gone while iCIMS is down).
  **Still open:** the 3 iCIMS employers return nothing until iCIMS DNS recovers; check the run log for the three warnings and confirm they clear.
  **Follow-up, on or after 2026-12-29:** test the three hosts again (`curl -sS -o /dev/null -w '%{http_code}' https://careers-dewberry.icims.com/sitemap.xml`,
  same for `careers-nrdc` and `careers-cadmusgroup`). The hosts have not resolved in DNS since 2026-12-21 (HTTP 520/504 on 12-17 to 12-20). If they still do not resolve,
  look for new careers hostnames on the employers' own sites (dewberry.com/careers, nrdc.org, cadmusgroup.com) and update the `sitemap:` entries in `companies.yml`
  (check `job_url` patterns and robots.txt for any new host).
  Idea, not built: keep each failed source's last good jobs and show a stale note (see the 2026-12-25 proposal in the chat; ask Josh).
- **DC Water's census row is wrong.** The "Oracle Cloud HCM" evidence was a supplier-registration link, not a careers page.
  Its real hiring system is unknown (https://www.dcwater.com/careers).
- **UVA and Oceana evidence is weak.** University of Virginia was classified Workday from a hostname only (the page was
  rate-limited; it was dropped from the final 115). Oceana's ADP hint came from a third-party snippet, so the census lists it
  as "not identified". Pepco/Exelon's "iCIMS" label came from a link to iCIMS's privacy page; its job pages look like another platform.
- **Workday hosts may block this connection for a while** (HTTP 429 on 8 of 11 tenants). Do not retry quickly, and stop on the first 429.
- **Scheduled runs:** the weekly discovery ran by schedule and succeeded (it committed `boards.json`). The first scheduled daily run is
  unobserved. GitHub scheduled runs can be delayed by hours or skipped.
- **Weekly discovery changes the Greenhouse board list a lot between weeks** (29 -> 22 boards on 2026-11-29: 9 dropped, 2 added). It re-tests
  every board against the current rules, so boards whose only matches are now excluded (Maryland, engineer, vehicle inspector) fall out; no live job lost.
- **Ashby `isRemote` can be false while the location text says Remote** (seen on stale 2024 postings); remote is read from the flag.
- **Seed list quality:** most slugs were chosen by probing, not by DC relevance; most DC employers are on systems we cannot pull.
- USAJobs keyword search matches the word anywhere, hence the series queries; federal entry-level sustainability supply is thin.

## 6. Next steps, in order
1. **NEXT ACTION: recall test with the user** (10 jobs she would apply to; check each against `jobs.json`; record the reason for each
   miss). It decides which of the next items matter.
2. Get the user's approval, then push the 180-day change and this file (done, see section 1 once updated); run "Daily jobs update" by hand and confirm 21 jobs
   (19 plus the 2 added) or explain any difference.
3. Check the first scheduled daily run in the Actions tab (2026-11-30, 10:17 UTC, may be late).
4. Run the optional USAJobs probe for series 0028 in a normal terminal.
5. Test Oracle HCM's job API for Arlington County, WMATA and Abt (3 requests plus robots).
6. Add more sitemap employers (Exelon, General Dynamics, WWF) if the recall test points there. Keep both test files passing.
7. Calibration with the user once coverage is wider; tune `keywords.yml`.

## Appendix A: census of 115 employers (employer | type | hiring system | careers URL)
Hiring system comes from careers-page evidence (redirect domain, link, or live board API) unless noted in section 5.
Counts by system: Custom/embedded not identified 32; Greenhouse 14 employers (15 boards, two for Apex); Workday 11;
Ashby 7; iCIMS 6; Lever 6; Unknown/blocked 6; NEOGOV 5; Oracle Cloud HCM 4; ADP 3; 2 each for Phenom, Jobvite,
Workable and Paylocity; 1 each for Taleo, Breezy, CATS, UKG, Cornerstone, TeamTailor, Rippling, JazzHR,
SmartRecruiters, PeopleAdmin, SAP SuccessFactors and the two own-portal sites (WRI, RFF).

| Employer | Type | System | Careers URL |
|---|---|---|---|
| ACEEE | Nonprofit | Custom / embedded (not identified) | https://www.aceee.org/careers/ |
| Alliance for the Chesapeake Bay | Nonprofit | Custom / embedded (not identified) | https://www.allianceforthebay.org/get-involved/careers/ |
| Alliance to Save Energy | Nonprofit | Custom / embedded (not identified) | https://www.ase.org/careers |
| American Clean Power Association | Nonprofit | Greenhouse | https://job-boards.greenhouse.io/americancleanpowerassociationacp |
| American Council on Renewable Energy | Nonprofit | JazzHR | https://acore.org/about/careers/ |
| American Forests | Nonprofit | Custom / embedded (not identified) | https://www.americanforests.org/tools-research-reports-and-guides/career-resources/ |
| Bezos Earth Fund | Nonprofit | Greenhouse | https://job-boards.greenhouse.io/bezosearthfund |
| Bipartisan Policy Center | Nonprofit | ADP | https://bipartisanpolicy.org/about-us/careers/ |
| CDP | Nonprofit | TeamTailor | https://www.cdp.net/en/careers |
| Carbon180 | Nonprofit | Workable | https://carbon180.org/careers/ |
| Cascade Climate | Nonprofit | Lever | https://jobs.lever.co/cascade-climate |
| Center for American Progress | Nonprofit | Jobvite | https://jobs.jobvite.com/progress/jobs |
| Center for Climate and Energy Solutions | Nonprofit | Paylocity | https://www.c2es.org/about/career-opportunities-at-c2es/ |
| Ceres | Nonprofit | Custom / embedded (not identified) | https://www.ceres.org/careers |
| Chesapeake Bay Foundation | Nonprofit | Paylocity | https://www.cbf.org/careers/ |
| Clean Air Task Force | Nonprofit | Breezy | https://www.catf.us/careers/ |
| Climate Central | Nonprofit | Custom / embedded (not identified) | https://www.climatecentral.org/what-we-do/jobs |
| Climate Imperative Foundation | Nonprofit | Greenhouse | https://job-boards.greenhouse.io/climateimperative |
| Climate Power | Nonprofit | Custom / embedded (not identified) | https://climatepower.us/careers/ |
| Conservation International | Nonprofit | Taleo | https://www.conservation.org/conservation-international-jobs |
| Earthjustice | Nonprofit | Jobvite | https://earthjustice.org/about/jobs |
| Edison Electric Institute | Nonprofit | Custom / embedded (not identified) | https://www.eei.org/about-eei/eei-careers |
| Environment America | Nonprofit | Custom / embedded (not identified) | https://environmentamerica.org/careers/ |
| Environmental Defense Fund | Nonprofit | Workday | https://www.edf.org/environmental-careers |
| Environmental Integrity Project | Nonprofit | Custom / embedded (not identified) | https://environmentalintegrity.org/about/careers/ |
| Environmental Investigation Agency | Nonprofit | Custom / embedded (not identified) | https://eia-global.org/careers |
| Environmental Law Institute | Nonprofit | ADP | https://www.eli.org/employment |
| Environmental Working Group | Nonprofit | Unknown (page blocks automated access) | https://www.ewg.org/about-us/careers |
| Environmental and Energy Study Institute | Nonprofit | Custom / embedded (not identified) | https://www.eesi.org/about/careers |
| Evergreen Action | Nonprofit | Greenhouse | https://job-boards.greenhouse.io/evergreenaction |
| Green America | Nonprofit | Custom / embedded (not identified) | https://www.greenamerica.org/about-us/careers |
| Greenpeace USA | Nonprofit | Greenhouse | https://job-boards.greenhouse.io/greenpeace |
| League of Conservation Voters | Nonprofit | Custom / embedded (not identified) | https://www.lcv.org/careers/ |
| National Audubon Society | Nonprofit | Workday | https://www.audubon.org/about/careers |
| National Wildlife Federation | Nonprofit | UKG/UltiPro | https://www.nwf.org/About-Us/Careers |
| Natural Resources Defense Council | Nonprofit | iCIMS | https://www.nrdc.org/careers |
| NatureServe | Nonprofit | Rippling | https://www.natureserve.org/careers |
| Oceana | Nonprofit | Custom / embedded (not identified) | https://oceana.org/employment-opportunities/ |
| Pacific Environment | Nonprofit | Lever | https://jobs.lever.co/pacific-environment |
| Pew Charitable Trusts | Nonprofit | Workday | https://www.pew.org/en/about/careers |
| RESOLVE | Nonprofit | Custom / embedded (not identified) | https://resolve.ngo/careers |
| RMI | Nonprofit | Workday | https://rmi.org/about/careers/ |
| Resources for the Future | Nonprofit | Own portal (rff.org/careers) | https://www.rff.org/careers/ |
| Sierra Club | Nonprofit | Lever | https://jobs.lever.co/sierraclub |
| Solar Energy Industries Association | Nonprofit | Unknown (page blocks automated access) | https://seia.org/careers |
| The Conservation Fund | Nonprofit | Custom / embedded (not identified) | https://www.conservationfund.org/about-us/careers/ |
| The Nature Conservancy | Nonprofit | Phenom | https://careers.tnc.org/us/en |
| The Wilderness Society | Nonprofit | Custom / embedded (not identified) | https://www.wilderness.org/careers-internships |
| Trust for Public Land | Nonprofit | CATS (catsone.com) | https://www.tpl.org/careers |
| U.S. Green Building Council | Nonprofit | ADP | https://www.usgbc.org/about/careers |
| Union of Concerned Scientists | Nonprofit | Workable | https://www.ucs.org/about/jobs |
| Winrock International | Nonprofit | Greenhouse | https://job-boards.greenhouse.io/winrock |
| World Bank Group | Nonprofit | Cornerstone | https://www.worldbank.org/ext/en/careers |
| World Resources Institute | Nonprofit | Own portal (careers.wri.org) | https://www.wri.org/careers |
| World Wildlife Fund | Nonprofit | iCIMS | https://www.worldwildlife.org/careers |
| AECOM | Consultancy | Custom / embedded (not identified) | https://aecom.com/careers/ |
| Abt Global | Consultancy | Oracle Cloud HCM | https://www.abtglobal.com/careers |
| Accenture Federal Services | Consultancy | Greenhouse | https://job-boards.greenhouse.io/accenturefederalservices |
| Apex Companies | Consultancy | Greenhouse | https://job-boards.greenhouse.io/apexcompaniescsw |
| Arcadia | Consultancy | Lever | https://jobs.lever.co/arcadia |
| Aurora Solar | Consultancy | Ashby | https://jobs.ashbyhq.com/aurorasolar |
| Booz Allen Hamilton | Consultancy | Workday | https://www.boozallen.com/careers.html |
| Cadmus / Resource Innovations | Consultancy | Workday | https://www.resource-innovations.com/careers |
| Cadmus Group | Consultancy | iCIMS | https://careers-cadmusgroup.icims.com/jobs/search |
| CarbonChain | Consultancy | Greenhouse | https://job-boards.greenhouse.io/carbonchain |
| Chemonics | Consultancy | Workday | https://www.chemonics.com/careers/ |
| Dandelion Energy | Consultancy | Ashby | https://jobs.ashbyhq.com/dandelion |
| Dewberry | Consultancy | iCIMS | https://www.dewberry.com/careers/ |
| ERM | Consultancy | Workday | https://www.erm.com/erm-careers/ |
| Eastern Research Group | Consultancy | Lever | https://jobs.lever.co/erg |
| Guidehouse | Consultancy | Workday | https://guidehouse.com/careers |
| ICF | Consultancy | Phenom | https://careers.icf.com/us/en |
| Isometric | Consultancy | Ashby | https://jobs.ashbyhq.com/isometric |
| Jacobs | Consultancy | Custom / embedded (not identified) | https://www.jacobs.com/careers-jacobs |
| RTI International | Consultancy | Custom / embedded (not identified) | https://www.rti.org/careers |
| Ramboll | Consultancy | SmartRecruiters | https://www.ramboll.com/why-join-ramboll |
| Sol Systems | Consultancy | Greenhouse | https://job-boards.greenhouse.io/solsystems |
| Summit Ridge Energy | Consultancy | Custom / embedded (not identified) | https://srenergy.com/ |
| Sweep | Consultancy | Ashby | https://jobs.ashbyhq.com/sweep |
| Sylvera | Consultancy | Ashby | https://jobs.ashbyhq.com/sylvera |
| Tetra Tech | Consultancy | Custom / embedded (not identified) | https://www.tetratech.com/careers/ |
| The Brattle Group | Consultancy | Greenhouse | https://job-boards.greenhouse.io/thebrattlegroup |
| WSP USA | Consultancy | Custom / embedded (not identified) | https://www.wsp.com/en-us/careers |
| Watershed | Consultancy | Ashby | https://jobs.ashbyhq.com/watershed |
| EnergyHub | Climate | Greenhouse | https://job-boards.greenhouse.io/energyhub |
| Generate Capital | Climate | Ashby | https://jobs.ashbyhq.com/generate |
| Hannon Armstrong | Climate | Lever | https://jobs.lever.co/hasi |
| Pivot Bio | Climate | Greenhouse | https://job-boards.greenhouse.io/pivotbio |
| Sunnova | Climate | Greenhouse | https://job-boards.greenhouse.io/sunnova |
| General Dynamics | Large company | iCIMS | https://careers-generaldynamics.icims.com/jobs/search |
| Arlington County, VA | Local gov | Oracle Cloud HCM | https://www.arlingtonva.us/Government/Careers |
| City of Alexandria, VA | Local gov | NEOGOV | https://www.alexandriava.gov/Jobs |
| City of Falls Church, VA | Local gov | Custom / embedded (not identified) | https://fallschurchva.exacthire.com/All_Open_Jobs_at_All_Locations?jobs=%5b%5d |
| Commonwealth of Virginia | Local gov | Unknown (page blocks automated access) | https://jobs.virginia.gov/ |
| DC Department of Energy & Environment | Local gov | Custom / embedded (not identified) | https://doee.dc.gov/page/green-pathways-employment-opportunities |
| DC Water | Local gov | Oracle Cloud HCM | https://www.dcwater.com/careers |
| District of Columbia Government | Local gov | Custom / embedded (not identified) | https://careers.dc.gov/ |
| Fairfax County, VA | Local gov | NEOGOV | https://www.fairfaxcounty.gov/topics/jobs |
| Fairfax Water | Local gov | NEOGOV | https://www.fairfaxwater.org/careers |
| Loudoun County, VA | Local gov | NEOGOV | https://www.loudoun.gov/jobs |
| Metropolitan Washington Council of Governments | Local gov | Custom / embedded (not identified) | https://www.mwcog.org/about-us/careers/ |
| Northern Virginia Regional Commission | Local gov | Custom / embedded (not identified) | https://www.novaregion.org/Jobs.aspx |
| Prince William County, VA | Local gov | NEOGOV | https://www.pwcva.gov/department/human-resources/careers |
| Virginia DEQ | Local gov | Unknown (page blocks automated access) | https://www.deq.virginia.gov/about-deq/careers |
| WMATA (Metro) | Local gov | Oracle Cloud HCM | https://www.wmata.com/about/careers.html |
| American University | University | Unknown (page blocks automated access) | https://www.american.edu/hr/careers/ |
| Catholic University of America | University | Unknown (page blocks automated access) | https://www.catholic.edu/careers |
| George Mason University | University | Custom / embedded (not identified) | https://jobs.gmu.edu/ |
| George Washington University | University | PeopleAdmin | https://careers.gwu.edu/?utm_medium=link&utm_campaign=gwhomepage-footer&utm_source=careers |
| Georgetown University | University | Workday | https://careers.georgetown.edu/ |
| Howard University | University | Workday | https://hr.howard.edu/careers |
| University of the District of Columbia | University | Custom / embedded (not identified) | https://www.udc.edu/human-resources/careers-udc |
| Dominion Energy | Utility | SAP SuccessFactors | https://careers.dominionenergy.com/ |
| Pepco / Exelon | Utility | iCIMS | https://jobs.exeloncorp.com/careers-home/ |
| Washington Gas / WGL (AltaGas) | Utility | Custom / embedded (not identified) | https://www.washingtongas.com/about-us/careers |

## Appendix C: census of 148 corporations (added 2026-12-01)
Larger companies and organizations that may post sustainability roles remote in the US or in DC, Arlington or Alexandria. Method: careers page found by URL guess, system from the final URL, redirect or links on the page (Workday identified from the URL domain only, never requested; LinkedIn never fetched; robots.txt read first; 1 request per second per host; stop on first 429, which happened only on SC Johnson). Pages whose robots.txt could not be read (HTTP 403 from the site's bot filter) were not fetched: system "unknown", URL unverified.
Greenhouse boards confirmed with a live request to boards-api.greenhouse.io (board name matches the employer); 7 of the 9 had no readable careers page evidence and were found by board-name probe (sweetgreen, Everlane, Bozzuto, Airbnb, Stripe, Cloudflare, Datadog). Sitemap source: robots allows, JobPosting JSON-LD on sampled pages, 1,000 job URLs or fewer.
Counts by system: unknown 69; Workday 16; Greenhouse 10; Radancy / TalentBrew 9; Phenom 9; SAP SuccessFactors 7; iCIMS 6; Oracle Cloud HCM 5; ADP 3; Avature 3; Workable 2; Teamtailor 2; Ashby 2; Eightfold 2; Recruitee 1; Paylocity 1; SmartRecruiters 1.
Persefoni is on Greenhouse by page evidence but its board slug returned 404, so it is on the places page. Over 1,000 job URLs, NOT added (L'Oreal later added by the user): Chipotle 8,372; L'Oreal 1,494; Citi 3,019; Capital One 1,917; Marriott International 29,174; Cisco 1,355.

| Employer | Type | System | Careers URL | Where it goes |
|---|---|---|---|---|
| Unilever | Consumer goods | Radancy / TalentBrew | https://careers.unilever.com/en | sitemap source |
| Procter & Gamble | Consumer goods | Phenom | https://www.pgcareers.com/us/en | sitemap source |
| Colgate-Palmolive | Consumer goods | SAP SuccessFactors | https://jobs.colgate.com/ | places page (Corporations) |
| The Clorox Company | Consumer goods | Workday | https://wd1.myworkdaysite.com/en-US/recruiting/clorox/Clorox | places page (Corporations) |
| Kimberly-Clark | Consumer goods | unknown | https://www.kimberly-clark.com/en-us/careers | places page (Corporations) |
| Church & Dwight | Consumer goods | Workday | https://churchdwight.wd1.myworkdayjobs.com/chdcareers | places page (Corporations) |
| Seventh Generation | Consumer goods | unknown | https://www.seventhgeneration.com/company | places page (Corporations) |
| SC Johnson | Consumer goods | unknown | https://www.scjohnson.com/en/careers | places page (Corporations) |
| Reckitt | Consumer goods | SAP SuccessFactors | https://careers.reckitt.com/ | places page (Corporations) |
| The Honest Company | Consumer goods | Greenhouse | https://honest.com/pages/careers | Greenhouse feed (9 jobs) |
| Nestle | Food and beverage | unknown | https://www.nestle.com/jobs | places page (Corporations) |
| Danone North America | Food and beverage | unknown | https://careers.danone.com/en-global/home.html | places page (Corporations) |
| General Mills | Food and beverage | Workday | https://genmills.wd1.myworkdayjobs.com/GMI_External_Careers | places page (Corporations) |
| Kellanova | Food and beverage | unknown | https://careers.kellanova.com/ | places page (Corporations) |
| Mondelez International | Food and beverage | unknown | https://www.mondelezinternational.com/careers/ | places page (Corporations) |
| The Hershey Company | Food and beverage | SAP SuccessFactors | https://www.thehersheycompany.com/en_us/careers.html | places page (Corporations) |
| Conagra Brands | Food and beverage | Phenom | https://careers.conagrabrands.com/us/en | sitemap source |
| Kraft Heinz | Food and beverage | unknown | https://careers.kraftheinzcompany.com/ | places page (Corporations) |
| PepsiCo | Food and beverage | iCIMS | https://www.pepsicojobs.com/main/ | places page (Corporations) |
| The Coca-Cola Company | Food and beverage | unknown | https://www.coca-colacompany.com/careers | places page (Corporations) |
| Tyson Foods | Food and beverage | Workday | https://tysonfoods.wd5.myworkdayjobs.com/TSN | places page (Corporations) |
| McCormick | Food and beverage | SAP SuccessFactors | https://careers.mccormick.com/?locale=en_US | places page (Corporations) |
| Simple Mills | Food and beverage | Workable | https://apply.workable.com/simple-mills-9/?lng=en | places page (Corporations) |
| Chobani | Food and beverage | unknown | https://chobani.com/pages/careers | places page (Corporations) |
| Oatly | Food and beverage | Teamtailor | https://careers.oatly.com/ | sitemap source |
| Beyond Meat | Food and beverage | unknown | https://www.beyondmeat.com/ | places page (Corporations) |
| Impossible Foods | Food and beverage | Ashby | https://impossiblefoods.com/careers | Ashby feed (0 jobs) |
| Ben & Jerry's | Food and beverage | unknown | https://www.benandjerrys.com/about-us/careers | places page (Corporations) |
| Mars | Food and beverage | Phenom | https://careers.mars.com/us/en | sitemap source |
| Starbucks | Food and beverage | Eightfold | https://careers.starbucks.com | places page (Corporations) |
| Keurig Dr Pepper | Food and beverage | Radancy / TalentBrew | https://careers.keurigdrpepper.com/en | sitemap source |
| sweetgreen | Food and beverage | Greenhouse | https://careers.sweetgreen.com | Greenhouse feed (70 jobs) |
| CAVA | Food and beverage | unknown | https://cava.com/careers | places page (Corporations) |
| Chipotle | Food and beverage | Radancy / TalentBrew | https://jobs.chipotle.com/ | over 1,000 job URLs: waiting for user decision |
| L'Oreal | Beauty | Radancy / TalentBrew | https://careers.loreal.com/en | sitemap source (added by the user's decision, 1,494 URLs) |
| Estee Lauder Companies | Beauty | unknown | https://www.elcompanies.com/en/careers | places page (Corporations) |
| Coty | Beauty | SAP SuccessFactors | https://careers.coty.com/ | places page (Corporations) |
| Sephora | Beauty | unknown | https://www.sephora.com/beauty/careers | places page (Corporations) |
| Ulta Beauty | Beauty | iCIMS | https://careers.ulta.com/careers/ | places page (Corporations) |
| e.l.f. Beauty | Beauty | unknown | https://www.elfbeauty.com/work-with-us | places page (Corporations) |
| Warby Parker | Fashion and retail | unknown | https://www.warbyparker.com/careers | places page (Corporations) |
| Patagonia | Fashion and retail | unknown | https://www.patagonia.com/careers/ | places page (Corporations) |
| Levi Strauss & Co. | Fashion and retail | unknown | https://www.levistrauss.com/ | places page (Corporations) |
| Nike | Fashion and retail | Workday | https://nike.wd1.myworkdayjobs.com/nke | places page (Corporations) |
| VF Corporation | Fashion and retail | Workday | https://vfc.wd5.myworkdayjobs.com/vfc_careers | places page (Corporations) |
| PVH | Fashion and retail | Phenom | https://careers.pvh.com/us/en | sitemap source |
| Ralph Lauren | Fashion and retail | unknown | https://corporate.ralphlauren.com/careers | places page (Corporations) |
| Gap Inc. | Fashion and retail | unknown | https://www.gapinc.com/en-us/careers | places page (Corporations) |
| Target | Fashion and retail | Workday | https://target.wd5.myworkdayjobs.com/targetcareers | places page (Corporations) |
| Walmart | Fashion and retail | unknown | https://careers.walmart.com/us/en/home | places page (Corporations) |
| The Home Depot | Fashion and retail | unknown | https://careers.homedepot.com/ | places page (Corporations) |
| IKEA US | Fashion and retail | unknown | https://jobs.ikea.com/en/ | places page (Corporations) |
| Allbirds | Fashion and retail | unknown | https://www.allbirds.com/pages/careers | places page (Corporations) |
| Everlane | Fashion and retail | Greenhouse | https://www.everlane.com/pages/careers | Greenhouse feed (31 jobs) |
| Kroger | Fashion and retail | Oracle Cloud HCM | https://www.krogerfamilycareers.com/en/sites/CX_2001 | places page (Corporations) |
| lululemon | Fashion and retail | unknown | https://corporate.lululemon.com/careers | places page (Corporations) |
| Under Armour | Fashion and retail | SAP SuccessFactors | https://careers.underarmour.com/ | places page (Corporations) |
| Milken Institute | Philanthropy and think tanks | ADP | https://milkeninstitute.org/about/careers | places page (Corporations) |
| Brookings Institution | Philanthropy and think tanks | iCIMS | https://www.brookings.edu/careers/ | places page (Corporations) |
| Urban Institute | Philanthropy and think tanks | Workday | https://urban.wd115.myworkdayjobs.com/Urban-Careers | places page (Corporations) |
| Rockefeller Foundation | Philanthropy and think tanks | ADP | https://www.rockefellerfoundation.org/about-us/careers/ | places page (Corporations) |
| Ford Foundation | Philanthropy and think tanks | Workday | https://fordfoundation.wd1.myworkdayjobs.com/FordFoundationCareerPage | places page (Corporations) |
| Gates Foundation | Philanthropy and think tanks | Workday | https://gatesfoundation.wd1.myworkdayjobs.com/Gates | places page (Corporations) |
| MacArthur Foundation | Philanthropy and think tanks | unknown | https://www.macfound.org/ | places page (Corporations) |
| Hewlett Foundation | Philanthropy and think tanks | unknown | https://hewlett.org/careers/ | places page (Corporations) |
| Bloomberg Philanthropies | Philanthropy and think tanks | Greenhouse | https://www.bloomberg.org/about/careers/ | Greenhouse feed (1 jobs) |
| Walton Family Foundation | Philanthropy and think tanks | unknown | https://www.waltonfamilyfoundation.org/careers | places page (Corporations) |
| Schmidt Sciences | Philanthropy and think tanks | unknown | https://www.schmidtsciences.org/careers/ | places page (Corporations) |
| Open Philanthropy | Philanthropy and think tanks | Ashby | https://coefficientgiving.org/about-us/careers/ | Ashby feed (2 jobs) |
| Aspen Institute | Philanthropy and think tanks | unknown | https://www.aspeninstitute.org/careers/ | places page (Corporations) |
| Carnegie Endowment | Philanthropy and think tanks | unknown | https://carnegieendowment.org/employment-opportunities-at-the-carnegie-endowment-for-international-peace | places page (Corporations) |
| CSIS | Philanthropy and think tanks | unknown | https://www.csis.org/about/careers-culture | places page (Corporations) |
| Atlantic Council | Philanthropy and think tanks | unknown | https://www.atlanticcouncil.org/careers/ | places page (Corporations) |
| Wilson Center | Philanthropy and think tanks | unknown | https://www.wilsoncenter.org/ | places page (Corporations) |
| RAND | Philanthropy and think tanks | unknown | https://www.rand.org/jobs.html | places page (Corporations) |
| Niskanen Center | Philanthropy and think tanks | unknown | https://www.niskanencenter.org/careers/ | places page (Corporations) |
| Third Way | Philanthropy and think tanks | Recruitee | https://www.thirdway.org/careers | places page (Corporations) |
| Energy Foundation | Philanthropy and think tanks | Paylocity | https://www.ef.org/about-us/careers/ | places page (Corporations) |
| ClimateWorks Foundation | Philanthropy and think tanks | Workable | https://www.climateworks.org/careers/ | places page (Corporations) |
| Climate Policy Initiative | Philanthropy and think tanks | unknown | https://www.climatepolicyinitiative.org/about-cpi/careers/ | places page (Corporations) |
| Inter-American Development Bank | Philanthropy and think tanks | unknown | https://www.iadb.org/ | places page (Corporations) |
| BlackRock | Finance | Radancy / TalentBrew | https://careers.blackrock.com/ | sitemap source |
| State Street | Finance | Phenom | https://careers.statestreet.com/global/en | sitemap source |
| JPMorgan Chase | Finance | Oracle Cloud HCM | https://www.jpmorganchase.com/careers?redirect=careers_jpm | places page (Corporations) |
| Citi | Finance | Radancy / TalentBrew | https://jobs.citi.com/ | over 1,000 job URLs: waiting for user decision |
| Bank of America | Finance | Avature | https://careers.bankofamerica.com/en-us | places page (Corporations) |
| Wells Fargo | Finance | unknown | https://www.wellsfargojobs.com/ | places page (Corporations) |
| Goldman Sachs | Finance | unknown | https://www.goldmansachs.com/careers/ | places page (Corporations) |
| Morgan Stanley | Finance | unknown | https://www.morganstanley.com/careers | places page (Corporations) |
| Fannie Mae | Finance | unknown | https://www.fanniemae.com/careers | places page (Corporations) |
| Freddie Mac | Finance | Phenom | https://careers.freddiemac.com/us/en | sitemap source |
| Capital One | Finance | Radancy / TalentBrew | https://www.capitalonecareers.com/ | over 1,000 job URLs: waiting for user decision |
| TIAA | Finance | Workday | https://tiaa.wd1.myworkdayjobs.com/en-US/Search | places page (Corporations) |
| The Carlyle Group | Finance | unknown | https://www.carlyle.com/careers | places page (Corporations) |
| MSCI | Finance | iCIMS | https://careers.msci.com/ | places page (Corporations) |
| S&P Global | Finance | iCIMS | https://careers.spglobal.com/jobs? | places page (Corporations) |
| Moody's | Finance | Radancy / TalentBrew | https://careers.moodys.com/en | sitemap source |
| Vanguard | Finance | unknown | https://www.vanguardjobs.com/ | places page (Corporations) |
| Prudential Financial | Finance | unknown | https://www.prudential.com/careers | places page (Corporations) |
| Swiss Re | Finance | SAP SuccessFactors | https://www.swissre.com/careers.html | places page (Corporations) |
| Visa | Finance | Workday | https://visa.wd5.myworkdayjobs.com/Visa | places page (Corporations) |
| Mastercard | Finance | Phenom | https://careers.mastercard.com/us/en/ | sitemap source |
| Amalgamated Bank | Finance | ADP | https://www.amalgamatedbank.com/careers | places page (Corporations) |
| CBRE | Real estate | unknown | https://www.cbre.com/careers | places page (Corporations) |
| JLL | Real estate | Workday | https://jll.wd1.myworkdayjobs.com/jllcareers | places page (Corporations) |
| Cushman & Wakefield | Real estate | Workday | https://cw.wd1.myworkdayjobs.com/External | places page (Corporations) |
| Brookfield | Real estate | unknown | https://www.brookfield.com/careers/life-at-brookfield | places page (Corporations) |
| Hines | Real estate | unknown | https://www.hines.com/careers | places page (Corporations) |
| BXP | Real estate | unknown | https://www.bxp.com/ | places page (Corporations) |
| JBG SMITH | Real estate | unknown | https://www.jbgsmith.com/careers | places page (Corporations) |
| Prologis | Real estate | unknown | https://www.prologis.com/careers | places page (Corporations) |
| Federal Realty | Real estate | iCIMS | https://www.federalrealty.com/about/careers/ | places page (Corporations) |
| Elme Communities | Real estate | unknown | https://www.elmecommunities.com/careers | places page (Corporations) |
| Bozzuto | Real estate | Greenhouse | https://www.bozzuto.com/careers | Greenhouse feed (134 jobs) |
| Greystar | Real estate | Radancy / TalentBrew | https://jobs.greystar.com | sitemap source |
| Marriott International | Hospitality | Oracle Cloud HCM | https://careers.marriott.com/ | over 1,000 job URLs: waiting for user decision |
| Hilton | Hospitality | Oracle Cloud HCM | https://jobs.hilton.com/ | places page (Corporations) |
| Hyatt | Hospitality | unknown | https://careers.hyatt.com/ | places page (Corporations) |
| IHG Hotels & Resorts | Hospitality | unknown | https://careers.ihg.com/ | places page (Corporations) |
| Host Hotels & Resorts | Hospitality | unknown | https://www.hosthotels.com/careers | places page (Corporations) |
| Choice Hotels | Hospitality | Workday | https://choicehotels.wd5.myworkdayjobs.com/HotelExternal | places page (Corporations) |
| Airbnb | Hospitality | Greenhouse | https://careers.airbnb.com/ | Greenhouse feed (187 jobs) |
| Sodexo | Hospitality | Avature | https://us.sodexo.com/careers | places page (Corporations) |
| Aramark | Hospitality | unknown | https://careers.aramark.com/ | places page (Corporations) |
| Microsoft | Tech | unknown | https://careers.microsoft.com/v2/global/en/home.html | places page (Corporations) |
| Google | Tech | unknown | https://www.google.com/about/careers/applications/ | places page (Corporations) |
| Apple | Tech | unknown | https://www.apple.com/careers/us/ | places page (Corporations) |
| Salesforce | Tech | unknown | https://www.salesforce.com/company/careers/?bc=DB | places page (Corporations) |
| Meta | Tech | unknown | https://www.metacareers.com/ | places page (Corporations) |
| IBM | Tech | unknown | https://www.ibm.com/careers | places page (Corporations) |
| Intel | Tech | unknown | https://jobs.intel.com/ | places page (Corporations) |
| Dell Technologies | Tech | Oracle Cloud HCM | https://enterpriseplatform.dell.com/hcmUI/CandidateExperience/en/sites/careers | places page (Corporations) |
| HP Inc. | Tech | unknown | https://careers.hp.com/ | places page (Corporations) |
| Cisco | Tech | Phenom | https://careers.cisco.com/global/en | over 1,000 job URLs: waiting for user decision |
| Adobe | Tech | Phenom | https://careers.adobe.com/us/en | places page (Corporations); tried as a sitemap source, but its job pages return HTTP 403 (262 of 262), so removed |
| ServiceNow | Tech | Avature | https://careers.servicenow.com/ | places page (Corporations) |
| Schneider Electric | Tech | unknown | https://www.se.com/ww/en/about-us/careers/overview/ | places page (Corporations) |
| Siemens | Tech | unknown | https://www.siemens.com/en-us/company/jobs/ | places page (Corporations) |
| Stripe | Tech | Greenhouse | https://stripe.com/careers | Greenhouse feed (765 jobs) |
| Twilio | Tech | Eightfold | https://jobs.twilio.com/careers | places page (Corporations) |
| Cloudflare | Tech | Greenhouse | https://www.cloudflare.com/careers/ | Greenhouse feed (541 jobs) |
| Datadog | Tech | Greenhouse | https://careers.datadoghq.com/ | Greenhouse feed (387 jobs) |
| Zillow | Tech | Workday | https://zillow.wd5.myworkdayjobs.com/Zillow_Group_External | places page (Corporations) |
| Workiva | Tech | unknown | https://www.workiva.com/careers | places page (Corporations) |
| Persefoni | Tech | Greenhouse | https://www.persefoni.com/company/careers | places page (Corporations) |
| Pachama | Tech | unknown | https://relae.co/ | places page (Corporations) |
| Normative | Tech | Teamtailor | https://careers.greenly.earth/ | sitemap source |
| Ecovadis | Tech | SmartRecruiters | https://ecovadis.com/careers/ | places page (Corporations) |

## Appendix B: the first 24 jobs the user reviewed (guard list)
Accuracy was approved on these. Later rules removed 9 of them on purpose: 3 engineer titles, 2 attorney titles,
the Carvana vehicle inspector, and 3 Maryland-only jobs. The other 15 are still live.

- Air Quality (AQ) Planner - Environmental Science Specialist | Jobgether | Remote (US)
- Environmental Specialist | Triumvirate Environmental | College Park, MD
- Army Readiness and Environmental Solutions (ARES) Support Specialist | Seneca Holdings | Remote (US)
- Supervisory Program Specialist (Environmental Response) | Department of Homeland Security | Washington, DC
- Commissioning Engineer, Renewables | Aypa Power | Remote (US)
- Environmental & Social Monitoring Specialist | Other Agencies and Independent Organizations | Washington, DC
- Environmental Scientist - Industrial Hygiene | Apex Companies | Manassas, VA; Rockville, MD
- Environmental Protection Specialist | Department of Veterans Affairs | Washington, DC
- Data and Program Manager, Campus Climate Initiative | Hillel International | Washington, DC
- Renewable Development Engineer - Power & Energy | Atwell, LLC | Remote (US)
- Entry Level Environmental Scientist/Engineer - Compliance | Erg | Arlington, VA | Fairfax, VA
- Sustainability Reporting Manager | Greenplaces | Remote (US)
- Trial Attorney - Environmental Defense Section (Open Continuous) | Department of Justice | Denver, Colorado | Washington, DC
- Y Analytics, Climate Impact, Associate | TPG Careers Page  | Washington, DC
- Y Analytics, Responsible Investing, Summer Research Assistant, Internship | TPG Careers Page  | Remote (US)
- Virginia State Safety & Emissions Inspector | Carvana | Springfield, VA
- Compliance & Sustainability Intelligence Manager, Textiles | Repurposeglobal | Remote (US)
- Sustainability data advisor | Watershed | Remote (US)
- Environmental Test Technician II | Rocket Lab Corporation | Silver Spring, MD
- Sr. Project Manager - Environmental | Apex Companies | Rockville, MD
- Trial Attorney for Appellate Matters - Environmental Defense Section (Open Continuous) | Department of Justice | Denver, Colorado | Washington, DC
- Data specialist | Watershed | Remote (US)
- Biological Scientist (Environmental) | Department of the Air Force | Maxwell AFB, Alabama | Davis Monthan AFB, Arizona | Edwards AFB,…
- Regulatory Affairs Analyst | Dandelion | Washington, DC
