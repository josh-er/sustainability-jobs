# Progress (read this first)

Free one-page sustainability job board for one person (DC area + remote US). A GitHub Action pulls
public feeds daily, scores jobs with plain rules (no AI), writes `site/jobs.json`, and publishes to GitHub
Pages. Owner: Josh (josh-er). Public repo: https://github.com/josh-er/sustainability-jobs
How things work and how to operate them: `README.md`. All tuning: `keywords.yml`. Boards: `companies.yml`
(hand-added) and `boards.json` (weekly discovery, do not edit).

## 1. Current state (as of 2026-11-29)
- Live site: https://josh-er.github.io/sustainability-jobs/
- Jobs shown: **15**. Source mix: Greenhouse 6, Lever 2, Ashby 3, USAJobs 4.
- Last successful "Daily jobs update" run: 2026-11-29 03:31 UTC (run 46220760484, started by hand).
  All runs so far were started by hand. The first scheduled run (daily 10:17 UTC) and the first weekly
  discovery run (Sundays 08:43 UTC) have not been observed yet. Check the Actions tab for them.
- Pulled by that run: Greenhouse 4,403, Lever 3,753, Ashby 283, USAJobs 44 (pass A 29, pass B 15).
  46 boards crawled, 0 errored. Kept: Greenhouse 6, Lever 2, Ashby 3, USAJobs 4 (pass A 2, pass B 2).
- Git: branch `main`, clean, everything pushed except possibly this file (see the last commit). No wip branches.
  Secrets `USAJOBS_EMAIL` and `USAJOBS_API_KEY` are set in the repo.
- Local runs: `pip install -r requirements.txt`; `python scripts/run.py` (skips USAJobs without the env vars);
  `python scripts/test_score.py` (34 rule tests, must pass). macOS python.org builds need `SSL_CERT_FILE=/etc/ssl/cert.pem`.

## 2. Done
- **Stage 1, data pull** (`scripts/fetch.py`): Greenhouse, Lever, Ashby public feeds (field names verified live),
  on-disk cache, rate limit per host, real User-Agent. Weekly discovery (`scripts/discover.py`) crawls community
  lists of board names (Feashliaa/job-board-aggregator) and keeps boards with a matching job.
- **Stage 2, scoring** (`scripts/score.py`, `keywords.yml`): title terms count most, capped description terms with
  boilerplate removal, supply-chain rule, level rule, 5-year experience cap, license and false-match exclusions,
  DC commute-zone location rule, dedupe by apply URL or company+title+location, 60-day age limit.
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

## 3. Decisions (do not re-litigate without new information)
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
- **Sitemap + JSON-LD source (ICF, TNC, Dewberry, NRDC, Cadmus): BUILT (committed, not pushed; first CI run takes ~20 min).** `scripts/sitemap_jobs.py`, config in `companies.yml` `sitemap:`, 42 tests in `scripts/test_sitemap.py`. Local run: pulled ICF 344, TNC 73, Dewberry 519, NRDC 22, Cadmus 19; kept 1 (ICF summer intern, description-only). 7 NRDC jobs hidden: location unknown. Exelon, General Dynamics, WWF not added. Original feasibility findings:
  robots.txt allows job pages on all five; sitemaps list job URLs (ICF 344, TNC 219, Dewberry 520, NRDC 23, Cadmus 20);
  job pages carry schema.org JobPosting JSON-LD. iCIMS pages (Dewberry, NRDC, Cadmus, General Dynamics) have title,
  datePosted, validThrough, hiringOrganization, jobLocation, description, url. Phenom pages (ICF, TNC) have title,
  datePosted, hiringOrganization, jobLocation, description. None has jobLocationType (remote flag) or
  applicantLocationRequirements, so remote must be read from the text. Raw strong-title counts by URL slug (before
  location, level and engineer filters): ICF 25, TNC 18, Dewberry 12, NRDC 4, Cadmus 2. Also readable the same way:
  Pepco/Exelon (91 URLs, JSON-LD including baseSalary, but its platform is not really iCIMS) and General Dynamics (8 URLs,
  0 hits). World Wildlife Fund: its sitemap listed only 1 URL, JSON-LD unverified. Plan: one generic reader (sitemap ->
  job URLs -> JSON-LD), at most 1 request per second per host, cache, same scoring rules, add to the failure rule, with a
  small config listing the sources. Not yet agreed with the user whether to build it.
- **"More places to look" page: BUILT (committed, not pushed)** from `employers_manual.yml` (83 employers) via `scripts/build_places.py` -> `site/places.html`. Original idea: Idea: a static page on the site linking the census employers we cannot
  pull (Workday, NEOGOV, custom and others), so the user can check them by hand. No design or code exists. The data
  source would be Appendix A. Needs the user's go-ahead and a design decision (separate page vs a link from the main page).
- **Recall test: NOT STARTED.** The user finds 10 jobs she would apply to (anywhere), then we check each against
  `jobs.json` and, for each miss, record why (source not covered, rule dropped it, or too old). The result decides which
  sources and rules to widen.
- **Optional USAJobs probe for series 0028: NOT RUN.** The script was written outside the repo and is gone (rewrite is
  about 30 lines). It queries 0028, 0401 and 1301 three ways (no location filter, DC area, remote), with and without
  `DatePosted=60`, printing the exact parameters and counts, to tell a supply limit from a query problem. It needs
  `USAJOBS_EMAIL` and `USAJOBS_API_KEY` in a normal terminal; this session cannot read the GitHub secrets.
- **Oracle HCM job API test (Arlington County, WMATA, Abt): NOT RUN.** Their candidate pages are JavaScript-only, with no
  robots.txt, no sitemaps and no JSON-LD. Oracle Candidate Experience sites normally have a public REST API; this is
  unverified. Test one request each (robots first, 1 request per second) before deciding on a connector.
- **Calibration with the user: NOT STARTED.** Pull a random sample of 50 jobs, label relevant or not, target 80 percent
  relevant, then tune `keywords.yml`. With 15 jobs the sample would be everything, so wait for wider coverage.

## 5. Known issues
- **DC Water's census row is wrong.** The "Oracle Cloud HCM" evidence was a supplier-registration link, not a careers page.
  Its real hiring system is unknown (https://www.dcwater.com/careers).
- **UVA and Oceana evidence is weak.** University of Virginia was classified Workday from a hostname only (the page was
  rate-limited; it was dropped from the final 115). Oceana's ADP hint came from a third-party snippet, so the census lists it
  as "not identified". Pepco/Exelon's "iCIMS" label came from a link to iCIMS's privacy page; its job pages look like another platform.
- **Workday hosts may block this connection for a while** (HTTP 429 on 8 of 11 tenants). Do not retry quickly, and stop on the first 429.
- **Scheduled runs unverified:** all runs so far were manual. Check the first scheduled daily run and the first weekly
  discovery run in the Actions tab. The discovery workflow commits `boards.json` and needs `contents: write`.
- **Ashby `isRemote` can be false while the location text says Remote** (seen on stale 2024 postings); remote is read from the flag.
- **Seed list quality:** most slugs were chosen by probing, not by DC relevance; most DC employers are on systems we cannot pull.
- USAJobs keyword search matches the word anywhere, hence the series queries; federal entry-level sustainability supply is thin.

## 6. Next steps, in order
1. **NEXT ACTION: recall test with the user** (10 jobs she would apply to; check each against `jobs.json`; record the
   reason for each miss). It decides which of the next items matter.
2. Run the optional USAJobs probe for series 0028 in a normal terminal (settles whether the series queries miss jobs).
3. Test Oracle HCM's job API for Arlington County, WMATA and Abt (3 requests plus robots).
4. If the user agrees, build the sitemap + JSON-LD source for the 5 employers (then Exelon, General Dynamics, WWF).
   Re-run the guard check against Appendix B and keep the 34 tests passing.
5. Build the "More places to look" page from Appendix A, if the user wants it.
6. Check the first scheduled daily and weekly runs in the Actions tab.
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
