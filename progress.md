# Progress

- [x] Stage 1: data pull (fetch.py, companies.yml, discovery)
- [x] Stage 2: scoring (score.py, keywords.yml)
- [x] Stage 3: site (desktop + 390px mobile, keyboard, hide, infinite scroll tested; 0 console errors)
- [x] First live run: 24 jobs (site live)
- [x] Change A: her rules (Maryland out of zone, no engineer/attorney/vehicle-inspection) + tests
- [x] Change B: project/program titles need a sustainability term in the title + tests
- [x] Change C: USAJobs by occupational series (code written; NOT yet run against the real API)
- [ ] Change D: Workable. ON HOLD, see below.
- [ ] Push approval, then run workflow and read log (check USAJobs pass counts and the 3 DC federal
      jobs from the saved 24: Supervisory Program Specialist (Environmental Response), Environmental &
      Social Monitoring Specialist, Environmental Protection Specialist, plus Biological Scientist (Environmental)).
- [ ] Calibration (needs Josh and the user)

## Workable (Change D) status
Feed is public, documented for programmatic use, no registration, limit one request per hour.
It is ONE feed of every Workable customer (https://www.workable.com/boards/workable.xml, gzip only,
no filtering, community project reports ~870 MB uncompressed), so there is no list of company
names to crawl. Field names verified live. Waiting on Josh's decision (spec step 3: stop if no list).
