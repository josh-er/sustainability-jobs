"""Rule tests. Run: python scripts/test_score.py   (exits non-zero on any failure)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score, sitemap_jobs  # noqa: E402

kw = score.load_keywords()


def J(title, loc="Washington, DC", desc="", remote=False, country=None, t=None):
    return dict(title=title, loc=loc, desc=desc, remote=remote, country=country, type_raw=t)


CASES = [
    # (name, job, expected shown)
    ("basic analyst", J("Sustainability Analyst"), True),
    ("director dropped", J("Director of Sustainability"), False),
    ("remote US", J("ESG Associate", "Remote - US", remote=True), True),
    ("remote other state", J("ESG Associate", "Remote - California", remote=True), False),
    ("remote Canada", J("ESG Associate", "Remote - Canada", remote=True), False),
    ("Baltimore hidden", J("ESG Associate", "Baltimore, MD"), False),
    ("Arlington VA", J("ESG Associate", "Arlington, VA"), True),
    ("Arlington TX", J("ESG Associate", "Arlington, TX"), False),
    ("experience > 5", J("Climate Policy Analyst", desc="Requires 7+ years of experience in policy."), False),
    ("experience <= 5", J("Climate Policy Analyst", desc="Requires 5+ years of experience in policy."), True),
    ("supply chain, no sustainability", J("Supply Chain Analyst", desc="Manage purchase orders."), False),
    ("supply chain, 2 phrases", J("Supply Chain Analyst", desc="Own Scope 3 supplier ESG and responsible sourcing programs."), True),
    ("sustainable sourcing title", J("Sustainable Sourcing Specialist"), True),
    ("janitorial environmental services", J("Environmental Services Aide"), False),
    ("description-only match", J("Project Analyst", desc="Work on sustainability, ESG reporting, carbon footprint and climate change."), True),
    ("boilerplate-only match", J("Project Analyst", desc="About Us\nWe care about sustainability, ESG, carbon footprint and climate change.\nDuties: spreadsheets."), False),
    ("license required", J("Sustainability Consultant", desc="Active PE license required."), False),
    ("intern hidden", J("Sustainability Intern", "Remote", remote=True), False),
    ("interns hidden", J("Climate Interns"), False),
    ("internship hidden", J("Summer Internship, Environmental Policy"), False),
    ("intern with a title term hidden", J("Environmental Intern"), False),
    ("internal is not intern", J("Internal Sustainability Analyst"), True),
    # her rule: senior / sr dropped (no exemptions)
    ("senior dropped", J("Senior Sustainability Analyst"), False),
    ("sr dropped", J("Sr Sustainability Analyst"), False),
    ("sr. dropped", J("Sustainability Analyst, Sr."), False),
    ("sr dropped, case", J("SR. ESG Associate"), False),
    ("senior dropped, remote", J("Senior ESG Associate", "Remote - US", remote=True), False),
    ("senior is a whole word", J("Seniority Sustainability Analyst"), True),
    ("sr is a whole word", J("Sustainability Analyst, Srinagar Program"), True),
    ("technical lead kept", J("Technical Lead, Sustainability Services"), True),
    ("senior technical lead hidden", J("Senior Technical Lead, Sustainability"), False),
    ("product manager kept", J("Product Manager, Utilities - Sustainability"), True),
    ("senior product manager hidden", J("Senior Product Manager, Sustainability"), False),
    ("Senior Product Manager hidden", J("Senior Product Manager"), False),
    ("sr product manager hidden", J("Sr. Product Manager, Utilities - Sustainability"), False),
    # Change A: her rules
    ("A1 Maryland-only hidden", J("Environmental Specialist", "College Park, MD"), False),
    ("A1 Maryland + Arlington kept", J("Environmental Specialist", "Arlington, VA; Rockville, MD"), True),
    ("A1 remote limited to Maryland hidden", J("Sustainability Analyst", "Remote - Maryland", remote=True), False),
    ("A1 US-wide remote kept", J("Sustainability Analyst", "Remote - US", remote=True), True),
    ("A2 engineer hidden", J("Commissioning Engineer, Renewables", "Remote - US", remote=True), False),
    ("A2 engineering hidden", J("Sustainability Engineering Analyst"), False),
    ("A3 attorney hidden", J("Trial Attorney - Environmental Defense Section"), False),
    ("A4 inspector hidden", J("Virginia State Safety & Emissions Inspector", "Springfield, VA"), False),
    ("A4 emissions still strong elsewhere", J("Emissions Reduction Analyst"), True),
    # Coach title (her rule)
    ("C coach hidden (Leland)", J("Climate Tech & Sustainability Coach", "Remote (US)", remote=True), False),
    ("C coaches hidden", J("Sustainability Coaches"), False),
    # Zone: Washington DC, Arlington, Alexandria + US-wide remote (her rule)
    ("Z Washington DC kept", J("ESG Associate", "Washington, DC"), True),
    ("Z Alexandria VA kept", J("ESG Associate", "Alexandria, VA"), True),
    ("Z Alexandria LA hidden", J("ESG Associate", "Alexandria, LA"), False),
    ("Z Fairfax hidden", J("Environmental Scientist II", "Fairfax, VA"), False),
    ("Z Falls Church hidden", J("Environmental Scientist II", "Falls Church, VA"), False),
    ("Z Loudoun hidden", J("Environmental Scientist II", "Leesburg, VA (Loudoun County)"), False),
    ("Z Reston hidden", J("Environmental Scientist II", "Reston, Virginia"), False),
    ("Z Prince William hidden", J("Environmental Scientist II", "Manassas, VA"), False),
    ("Z Northern Virginia hidden", J("Environmental Scientist II", "Northern Virginia"), False),
    ("Z Fairfax + Arlington kept", J("Environmental Scientist II", "Fairfax, VA | Arlington, VA"), True),
    ("Z remote Virginia hidden", J("Sustainability Analyst", "Remote - Virginia", remote=True), False),
    # Change B: project / program roles
    ("B sustainability program manager", J("Sustainability Program Manager"), True),
    ("B generic program manager", J("Program Manager, IT Infrastructure"), False),
    ("B generic project coordinator", J("Project Coordinator"), False),
    ("B program analyst needs term", J("Program Analyst"), False),
    ("B climate program analyst", J("Climate Program Analyst"), True),
    ("B no ranking boost", J("Sustainability Program Manager"), True),
    ("counsel hidden", J("Associate General Counsel, Sustainability"), False),
    ("counsel hidden, climate", J("Climate Counsel"), False),
]

bad = 0
for name, job, want in CASES:
    got, res = score.evaluate(job, kw)
    if got != want:
        bad += 1
        print(f"FAIL {name}: expected {want}, got {got} ({res.get('reason')})")
# B: program-management titles get no boost relative to an equivalent title
a = score.evaluate(J("Sustainability Program Manager"), kw)[1]["score"]
b = score.evaluate(J("Sustainability Specialist"), kw)[1]["score"]
if a > b:
    bad += 1
    print(f"FAIL B boost: program manager {a} > specialist {b}")
# hourly pay is hidden; no pay data stays; salaried stays
import fetch  # noqa: E402
P = lambda title="Sustainability Analyst", **kw_: {**J(title, desc=kw_.pop("desc", "")), **kw_}
HOURLY = [("pay field /hr hidden", not score.evaluate(P(pay="$18–$20/hr", ats="lever"), kw)[0]),
          ("no pay data stays", score.evaluate(P(pay=None, ats="lever"), kw)[0]),
          ("salary stays", score.evaluate(P(pay="$90k–$110k/yr", ats="ashby"), kw)[0]),
          ("JSON-LD HOUR hidden", not score.evaluate(P(pay=sitemap_jobs.pay_string({"baseSalary": {"currency": "USD", "value": {"minValue": 25, "maxValue": 30, "unitText": "HOUR"}}}), ats="sitemap"), kw)[0]),
          ("JSON-LD YEAR stays", score.evaluate(P(pay=sitemap_jobs.pay_string({"baseSalary": {"currency": "USD", "value": {"minValue": 80000, "maxValue": 95000, "unitText": "YEAR"}}}), ats="sitemap"), kw)[0]),
          ("USAJobs PH hidden", not score.evaluate(P(pay=fetch._usajob({"PositionRemuneration": [{"MinimumRange": "22.5", "MaximumRange": "30", "RateIntervalCode": "PH"}], "PositionTitle": "x"})["pay"], ats="usajobs"), kw)[0]),
          ("USAJobs PA stays", score.evaluate(P(pay=fetch._usajob({"PositionRemuneration": [{"MinimumRange": "70000", "MaximumRange": "95000", "RateIntervalCode": "PA"}], "PositionTitle": "x"})["pay"], ats="usajobs"), kw)[0]),
          ("Lever interval hour hidden", not score.evaluate(P(pay=fetch.money(20, 25, "hour"), ats="lever"), kw)[0]),
          ("Ashby HOUR hidden", not score.evaluate(P(pay=fetch.money(20, 25, "hour"), ats="ashby"), kw)[0]),
          ("Greenhouse $22 hidden", not score.evaluate(P(pay=fetch.money(22, 22), ats="greenhouse"), kw)[0]),
          ("Greenhouse text per hour hidden", not score.evaluate(P(ats="greenhouse", desc="The pay is $22 per hour."), kw)[0]),
          ("Lever text /hr hidden", not score.evaluate(P(ats="lever", desc="Pay: $18-$20/hr, 15 hours a week."), kw)[0]),
          ("Ashby text hourly range hidden", not score.evaluate(P(ats="ashby", desc="Range $25 to $30 hourly."), kw)[0]),
          ("text says hours per week stays", score.evaluate(P(ats="lever", desc="15 hours per week, $60,000 a year."), kw)[0]),
          ("text hourly outside feeds ignored", score.evaluate(P(ats="sitemap", pay=None, desc="$22 per hour"), kw)[0]),
          ("temporary stays", score.evaluate(P(t="Temporary", pay="$90k/yr", ats="lever"), kw)[0])]
for name, ok in HOURLY:
    if not ok:
        bad += 1
        print(f"FAIL {name}")
# age limit: 180 days (see run.py)
# mission_no_title_term: off by default; on only for jobs at a mission employer with a level word
MJ = lambda title, loc="Washington, DC": {**J(title, loc), "mission": True}
kw_off = score.load_keywords()
kw_off["mission_no_title_term"] = False
kw_on = score.load_keywords()
MISSION = [("mission rule is on in keywords.yml (2026-12-06 decision)", kw["mission_no_title_term"] is True),
           ("off: mission job without term hidden", not score.evaluate(MJ("Executive Assistant"), kw_off)[0]),
           ("on: mission job shown", score.evaluate(MJ("Executive Assistant"), kw_on)[0]),
           ("on: non-mission job hidden", not score.evaluate(J("Executive Assistant"), kw_on)[0]),
           ("on: no level word hidden", not score.evaluate(MJ("Office Manager"), kw_on)[0]),
           ("on: engineer still hidden", not score.evaluate(MJ("Associate Engineer"), kw_on)[0]),
           ("on: location still applies", not score.evaluate(MJ("Program Associate", "Denver, CO"), kw_on)[0]),
           ("on: intern hidden", not score.evaluate(MJ("Summer Intern"), kw_on)[0]),
           ("on: internship hidden", not score.evaluate(MJ("Policy Internship"), kw_on)[0]),
           ("on: interns hidden", not score.evaluate(MJ("Communications Interns"), kw_on)[0]),
           ("intern is not a mission level word", "intern" not in kw["mission_level_words"] and "internship" not in kw["mission_level_words"]),
           ("on: fellow", score.evaluate(MJ("Tribal Engagement Fellow"), kw_on)[0]),
           ("on: fellowship", score.evaluate(MJ("Climate Policy Fellowship"), kw_on)[0]),
           ("on: internal is not intern", not score.evaluate(MJ("Internal Communications Manager"), kw_on)[0]),
           ("on: program analyst rule kept", not score.evaluate(MJ("Program Analyst"), kw_on)[0])]
for name, ok in MISSION:
    if not ok:
        bad += 1
        print(f"FAIL {name}")
import run  # noqa: E402
from datetime import date, timedelta  # noqa: E402
today = date(2026, 11, 29)
cut = run.age_cutoff(today)
AGE = [("age limit is 180", run.MAX_AGE_DAYS == 180),
       ("150 days old kept", (today - timedelta(days=150)).isoformat() >= cut),
       ("180 days old kept", (today - timedelta(days=180)).isoformat() >= cut),
       ("181 days old dropped", (today - timedelta(days=181)).isoformat() < cut)]
for name, ok in AGE:
    if not ok:
        bad += 1
        print(f"FAIL {name}")
def _st(name, urls):
    return {"employer": name, "urls": urls}
_ok = [_st(f"E{i}", 100) for i in range(19)]
DEAD = [("no empty sitemaps: nothing skipped, no failure", run.empty_sitemaps(_ok) == ([], None)),
        ("3 of 22 dead (the Dewberry/NRDC/Cadmus case): skipped, no failure",
         run.empty_sitemaps(_ok + [_st("D", 0), _st("N", 0), _st("C", 0)]) == (["D", "N", "C"], None)),
        ("1 of 1 dead: fails", run.empty_sitemaps([_st("D", 0)])[1] is not None),
        ("8 of 22 dead (>30%): fails and names them", "E-dead" in (run.empty_sitemaps(_ok[:14] + [_st(f"E-dead{i}", 0) for i in range(8)])[1] or "")),
        ("no sitemap sources: no failure", run.empty_sitemaps([]) == ([], None))]
for name, ok in DEAD:
    if not ok:
        bad += 1
        print(f"FAIL {name}")
total = len(CASES) + 1 + len(AGE) + len(MISSION) + len(HOURLY) + len(DEAD)
print(f"{total - bad}/{total} passed")
sys.exit(1 if bad else 0)
