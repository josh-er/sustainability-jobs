"""Tests for the sitemap + JSON-LD source. Run: python scripts/test_sitemap.py (exits non-zero on failure).
Fixtures are real job pages saved in tests/fixtures/."""
import json
import sys
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402
import sitemap_jobs as sj  # noqa: E402

FIX = Path(__file__).resolve().parent.parent / "tests" / "fixtures"
kw = score.load_keywords()
bad = n = 0


def check(name, cond, extra=""):
    global bad, n
    n += 1
    if not cond:
        bad += 1
        print(f"FAIL {name} {extra}")


def page(name, employer="E"):
    return sj.parse_page((FIX / f"{name}.html").read_text(errors="replace"), f"https://example.org/{name}", employer)


def ld(**fields):
    """Minimal page with one JobPosting JSON-LD block."""
    body = json.dumps({"@context": "http://schema.org", "@type": "JobPosting", **fields})
    return f'<html><head><script type="application/ld+json">{body}</script></head></html>'


# ---- parsing real pages (2 per employer) ----
j = page("icf_energy_markets_remote", "ICF")
check("icf title", j["title"].startswith("Energy Markets Consultant"))
check("icf company is the configured name, not the JSON-LD junk", j["company"] == "ICF")
check("icf posted", j["posted"] == "2026-11-25")
check("icf description is text, not escaped html", "<p>" not in j["desc"] and "&lt;" not in j["desc"] and "Energy" in j["desc"])
check("icf multi-location", "Washington, DC" in j["loc"] and "Boston" in j["loc"])
check("icf efficiency", page("icf_energy_efficiency")["loc"].startswith("Albuquerque"))
check("tnc burn crew", page("tnc_burn_crew")["loc"] == "Willmar, Minnesota")
check("tnc renewable", page("tnc_renewable_energy")["title"] == "Renewable Energy Project Manager")
d = page("dewberry_staff_civil")
check("dewberry pay from salaryCurrency text", d["pay"] == "$82k–$97k/yr", d["pay"])
check("dewberry location", d["loc"] == "Richmond, VA")
check("dewberry validThrough", d["valid_through"] == "2027-11-25")
check("dewberry planner two locations", page("dewberry_sustainability_planner")["loc"] == "Parsippany, NJ; New York, NY")
check("nrdc DC", page("nrdc_forest_policy")["loc"] == "Washington, DC")
check("nrdc 'Any NRDC office' is not a location", page("nrdc_innovation_hub")["loc"] == "")
c = page("cadmus_water_specialist")
check("cadmus UNAVAILABLE address falls back to page title 'Remote - US'", c["loc"] == "Remote - US" and c["remote"], c["loc"])
check("cadmus decarbonization", page("cadmus_decarbonization")["title"] == "Building Decarbonization Analyst")

# ---- partial JSON-LD: nothing may raise ----
check("no JSON-LD -> None", sj.parse_page("<html>nope</html>", "u", "E") is None)
check("broken JSON-LD -> None", sj.parse_page('<script type="application/ld+json">{oops</script>', "u", "E") is None)
p = sj.parse_page(ld(title="Climate Analyst"), "u", "E")
check("title only", p["title"] == "Climate Analyst" and p["loc"] == "" and p["pay"] is None and p["posted"] is None and p["desc"] == "")
p = sj.parse_page(ld(title="Climate Analyst", jobLocation="Arlington, VA", hiringOrganization="Acme"), "u", "E")
check("string location and string org", p["loc"] == "Arlington, VA" and p["org_name"] == "Acme")
p = sj.parse_page(ld(title="T", jobLocation={"address": {"addressLocality": "Reston", "addressRegion": "VA"}}), "u", "E")
check("single dict location", p["loc"] == "Reston, VA")
p = sj.parse_page(ld(title="T", baseSalary={"currency": "USD", "value": {"minValue": 70000, "maxValue": 90000, "unitText": "YEAR"}}), "u", "E")
check("baseSalary range", p["pay"] == "$70k–$90k/yr", p["pay"])
p = sj.parse_page(ld(title="T", baseSalary={"currency": "USD", "value": {"value": 32, "unitText": "HOUR"}}), "u", "E")
check("baseSalary hourly", p["pay"] == "$32/hr", p["pay"])
p = sj.parse_page(ld(title="T", baseSalary="garbage"), "u", "E")
check("bad baseSalary ignored", p["pay"] is None)
g = '<script type="application/ld+json">{"@graph":[{"@type":"WebPage"},{"@type":"JobPosting","title":"Graph Job"}]}</script>'
check("@graph", sj.parse_page(g, "u", "E")["title"] == "Graph Job")

# ---- remote detection ----
check("TELECOMMUTE flag", sj.parse_page(ld(title="Analyst", jobLocationType="TELECOMMUTE",
      applicantLocationRequirements={"@type": "Country", "name": "USA"}), "u", "E")["remote"])
check("remote in location text", sj.parse_page(ld(title="Analyst", jobLocation="Remote - US"), "u", "E")["remote"])
check("remote in title", sj.parse_page(ld(title="Analyst (Remote)", jobLocation="Denver, CO"), "u", "E")["remote"])
check("remote in description", sj.parse_page(ld(title="Analyst", jobLocation="Denver, CO",
      description="<p>This is a fully remote position.</p>"), "u", "E")["remote"])
check("TNC style Remote_VA is remote", sj.parse_page(ld(title="Analyst", jobLocation="Remote_VA, VA"), "u", "E")["remote"])
check("on-site is not remote", not sj.parse_page(ld(title="Analyst", jobLocation="Denver, CO",
      description="<p>Office based. Some remote sensing experience.</p>"), "u", "E")["remote"])
check("ICF 'US Remote' with office list is remote", page("icf_energy_markets_remote")["remote"])

# ---- location through the existing rules ----
def verdict(job):
    return score.evaluate(job, kw)[0]

check("DC job kept", verdict(page("nrdc_forest_policy") | {"title": "Climate Policy Analyst", "desc": ""}))
check("Richmond VA is outside the commute zone", not verdict(page("dewberry_staff_civil") | {"title": "Sustainability Analyst", "desc": ""}))
check("US-wide remote kept", verdict(page("cadmus_water_specialist") | {"title": "Water Sustainability Analyst", "desc": ""}))
check("remote with multi-city list and US hint kept", verdict(page("icf_energy_markets_remote") | {"title": "Climate Analyst", "desc": ""}))
check("unknown location is empty (caller hides and logs it)", page("nrdc_innovation_hub")["loc"] == "")

# ---- sitemap + limits ----
SM = ('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://h.example/jobs/intro</loc></url>'
      '<url><loc>https://h.example/jobs/12/a-job/job</loc><lastmod>2026-11-01T10:00:00-05:00</lastmod></url>'
      '<url><loc>https://h.example/jobs/13/b-job/job</loc></url></urlset>')
urls, kids = sj.parse_sitemap(SM)
check("sitemap urls + lastmod", len(urls) == 3 and urls[1][1].startswith("2026-11-01") and urls[2][1] is None and not kids)
_, kids = sj.parse_sitemap('<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><sitemap><loc>https://h/s1.xml</loc></sitemap></sitemapindex>')
check("sitemap index", kids == ["https://h/s1.xml"])

orig_http, orig_robots = sj._http, sj.robots_allows
sj.robots_allows = lambda u: True
sj._http = lambda url, accept="*/*": SM
check("job URL filter", [u for u, _ in sj.job_urls("https://h.example/sitemap.xml", r"/jobs/\d+/")] ==
      ["https://h.example/jobs/12/a-job/job", "https://h.example/jobs/13/b-job/job"])
sj._http, sj.robots_allows = orig_http, orig_robots

check("non-ASCII and space in URL are percent-encoded", sj.ascii_url("https://h/job/R1/Home Advisor\u202f-Field—REMOTE") ==
      "https://h/job/R1/Home%20Advisor%E2%80%AF-Field%E2%80%94REMOTE")
check("existing %XX kept", sj.ascii_url("https://h/jobs/1/a%2cb/job") == "https://h/jobs/1/a%2cb/job")

# 429 stops the host: the second request is refused without touching the network
calls = []
class FakeResp:
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def read(self): return b""
def fake_urlopen(req, timeout=0):
    calls.append(req.full_url)
    raise urllib.error.HTTPError(req.full_url, 429, "Too Many Requests", {}, None)
orig_open, orig_gap = sj.urllib.request.urlopen, sj.HOST_GAP
sj.urllib.request.urlopen, sj.HOST_GAP = fake_urlopen, 0
try:
    for _ in range(2):
        try:
            sj._http("https://blocked.example/a")
        except sj.Blocked:
            pass
    check("host stopped at first 429", len(calls) == 1 and "blocked.example" in sj._stopped, str(calls))
finally:
    sj.urllib.request.urlopen, sj.HOST_GAP = orig_open, orig_gap
    sj._stopped.clear()

print(f"{n - bad}/{n} passed")
sys.exit(1 if bad else 0)
