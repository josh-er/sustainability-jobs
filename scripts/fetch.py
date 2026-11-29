"""Stage 1: pull jobs from public feeds into one normalized shape.

Every fetcher returns a list of dicts with these keys:
  ats, company, title, url, loc, remote, country, type_raw, pay, posted, desc
"""
import hashlib
import json
import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / ".cache"
UA = "sustainability-jobs-bot/1.0 (personal, non-commercial job board; public feeds only)"

# Minimum seconds between requests to the same host (rate limit).
MIN_INTERVAL = {"data.usajobs.gov": 1.0}
DEFAULT_INTERVAL = 0.08
_last = {}
_lock = threading.Lock()


class NotFound(Exception):
    pass


def _wait(host):
    gap = MIN_INTERVAL.get(host, DEFAULT_INTERVAL)
    with _lock:
        now = time.monotonic()
        at = max(now, _last.get(host, 0) + gap)
        _last[host] = at
    if at > now:
        time.sleep(at - now)


def get_json(url, headers=None, ttl=12 * 3600):
    """GET json with an on-disk cache. Raises NotFound on 404, RuntimeError otherwise."""
    CACHE_DIR.mkdir(exist_ok=True)
    key = hashlib.sha1((url + json.dumps(headers and sorted(
        (k, v) for k, v in headers.items() if k != "Authorization-Key"))).encode()).hexdigest()
    path = CACHE_DIR / key
    if path.exists() and time.time() - path.stat().st_mtime < ttl:
        return json.loads(path.read_text())
    host = urllib.parse.urlsplit(url).netloc
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    last_err = None
    for attempt in range(3):
        _wait(host)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                body = r.read()
            data = json.loads(body)
            path.write_bytes(body)
            return data
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise NotFound(url)
            last_err = f"HTTP {e.code}"
            if e.code not in (429, 500, 502, 503, 504):
                break
        except Exception as e:  # network, timeout, bad json
            last_err = repr(e)
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"{url}: {last_err}")


# ---------- text helpers ----------

class _Text(HTMLParser):
    BLOCK = {"p", "div", "br", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "tr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []

    def handle_starttag(self, tag, attrs):
        if tag in self.BLOCK:
            self.out.append("\n")
        if tag == "li":
            self.out.append("• ")

    def handle_endtag(self, tag):
        if tag in self.BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        self.out.append(data)


def html_to_text(html_str):
    """HTML (possibly entity-escaped twice, as Greenhouse does) -> plain text lines."""
    if not html_str:
        return ""
    if "&lt;" in html_str and "<" not in html_str:
        import html as _h
        html_str = _h.unescape(html_str)
    p = _Text()
    p.feed(html_str)
    lines = [re.sub(r"[ \t ]+", " ", ln).strip() for ln in "".join(p.out).split("\n")]
    return "\n".join(ln for ln in lines if ln)


def iso_date(value):
    """ISO string or epoch-ms -> 'YYYY-MM-DD' (UTC) or None."""
    if value in (None, ""):
        return None
    try:
        if isinstance(value, (int, float)):
            return datetime.fromtimestamp(value / 1000, timezone.utc).strftime("%Y-%m-%d")
        return str(value)[:10]
    except Exception:
        return None


def money(lo, hi, interval="year", currency="USD"):
    """Format a pay range, or None if not USD / not usable."""
    if currency not in (None, "USD") or not (lo or hi):
        return None

    def f(v):
        v = float(v)
        if interval == "hour":
            return f"${v:,.2f}".rstrip("0").rstrip(".") if v % 1 else f"${v:,.0f}"
        return f"${v / 1000:,.0f}k" if v >= 10000 else f"${v:,.0f}"
    lo, hi = (lo or hi), (hi or lo)
    if interval == "year" and float(hi) < 1000:  # e.g. Greenhouse gives no interval: $22 means /hr
        interval = "hour"
    s = f(lo) if float(lo) == float(hi) else f"{f(lo)}–{f(hi)}"
    return f"{s}/{'hr' if interval == 'hour' else 'yr'}"


# ---------- Greenhouse / Lever / Ashby ----------

def fetch_greenhouse(slug, name, content=True):
    url = f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs"
    if content:
        url += "?content=true&pay_transparency=true"
    out = []
    for j in get_json(url)["jobs"]:
        loc = (j.get("location") or {}).get("name") or ""
        meta = " ".join(str(m.get("value")) for m in j.get("metadata") or []
                        if "location type" in (m.get("name") or "").lower()
                        or "workplace" in (m.get("name") or "").lower())
        pay = None
        for r in j.get("pay_input_ranges") or []:
            pay = money((r.get("min_cents") or 0) / 100, (r.get("max_cents") or 0) / 100,
                        "year", r.get("currency_type"))
            if pay:
                break
        out.append(dict(
            ats="greenhouse", company=j.get("company_name") or name, title=j.get("title") or "",
            url=j.get("absolute_url"), loc=loc, remote="remote" in (loc + " " + meta).lower(),
            country=None, type_raw=None, pay=pay,
            posted=iso_date(j.get("first_published") or j.get("updated_at")),
            desc=html_to_text(j.get("content")) if content else ""))
    return out


def fetch_lever(slug, name):
    out = []
    for j in get_json(f"https://api.lever.co/v0/postings/{slug}?mode=json"):
        cat = j.get("categories") or {}
        locs = cat.get("allLocations") or [cat.get("location") or ""]
        sal = j.get("salaryRange") or {}
        pay = money(sal.get("min"), sal.get("max"),
                    "hour" if "hour" in (sal.get("interval") or "") else "year", sal.get("currency"))
        parts = [j.get("description"), *[f"<h3>{x.get('text', '')}</h3>{x.get('content', '')}"
                                         for x in j.get("lists") or []], j.get("additional")]
        out.append(dict(
            ats="lever", company=name, title=j.get("text") or "", url=j.get("hostedUrl"),
            loc=" | ".join(x for x in locs if x), remote=j.get("workplaceType") == "remote",
            country=j.get("country"), type_raw=cat.get("commitment"), pay=pay,
            posted=iso_date(j.get("createdAt")),
            desc=html_to_text("".join(p for p in parts if p))))
    return out


def fetch_ashby(slug, name):
    out = []
    data = get_json(f"https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=true")
    for j in data["jobs"]:
        if j.get("isListed") is False:
            continue
        locs = [j.get("location")] + [s.get("location") for s in j.get("secondaryLocations") or []]
        pay = None
        for tier in (j.get("compensation") or {}).get("compensationTiers") or []:
            for c in tier.get("components") or []:
                if c.get("compensationType") == "Salary" and (c.get("minValue") or c.get("maxValue")):
                    pay = money(c.get("minValue"), c.get("maxValue"),
                                "hour" if "HOUR" in (c.get("interval") or "").upper() else "year",
                                c.get("currencyCode"))
                    break
            if pay:
                break
        addr = (j.get("address") or {}).get("postalAddress") or {}
        out.append(dict(
            ats="ashby", company=name, title=j.get("title") or "", url=j.get("jobUrl"),
            loc=" | ".join(x for x in locs if x),
            remote=bool(j.get("isRemote")) or j.get("workplaceType") == "Remote",
            country=addr.get("addressCountry"), type_raw=j.get("employmentType"), pay=pay,
            posted=iso_date(j.get("publishedAt")), desc=html_to_text(j.get("descriptionHtml"))))
    return out


FETCHERS = {"greenhouse": fetch_greenhouse, "lever": fetch_lever, "ashby": fetch_ashby}


# ---------- USAJobs ----------

# Pass A: occupational series that fit environmental / natural-resource / sustainability work
# (codes checked against https://data.usajobs.gov/api/codelist/occupationalseries).
USAJOBS_SERIES_A = {
    "0028": "Environmental Protection Specialist", "0029": "Environmental Protection Assistant",
    "0401": "General Natural Resources Management and Biological Sciences", "0408": "Ecology",
    "0460": "Forestry", "0457": "Soil Conservation", "1301": "General Physical Science"}
# Pass B: general program series, only combined with a sustainability keyword.
USAJOBS_SERIES_B = {"0343": "Management and Program Analysis", "0301": "Miscellaneous Administration and Program"}
USAJOBS_KEYWORDS_B = ["sustainability", "environmental", "climate", "energy"]
USAJOBS_SCOPES = {"dc": {"LocationName": "Washington, District of Columbia", "Radius": "40"},
                  "remote": {"RemoteIndicator": "True"}}


def usajobs_configured():
    return bool(os.environ.get("USAJOBS_EMAIL") and os.environ.get("USAJOBS_API_KEY"))


def fetch_usajobs(log=print):
    """One run per day (23h cache). Pass A: series x (DC area, remote). Pass B: program series x
    keyword x (DC area, remote). 500 results per page, all pages. De-duplicated by PositionURI."""
    headers = {"Host": "data.usajobs.gov", "User-Agent": os.environ["USAJOBS_EMAIL"],
               "Authorization-Key": os.environ["USAJOBS_API_KEY"]}
    seen, out = set(), []

    def query(label, base):
        raw = new = 0
        for scope, extra in USAJOBS_SCOPES.items():
            page = 1
            while True:
                q = {"DatePosted": "60", "ResultsPerPage": "500", "Page": str(page), **base, **extra}
                res = get_json("https://data.usajobs.gov/api/search?" + urllib.parse.urlencode(q),
                               headers, ttl=23 * 3600)["SearchResult"]
                items = res.get("SearchResultItems") or []
                for it in items:
                    m = it["MatchedObjectDescriptor"]
                    raw += 1
                    if m.get("PositionURI") in seen:
                        continue
                    seen.add(m.get("PositionURI"))
                    if not out:
                        log("usajobs: raw fields: " + ", ".join(sorted(m)))
                        log("usajobs: raw Details fields: " + ", ".join(sorted((m.get("UserArea") or {}).get("Details") or {})))
                    job = _usajob(m)
                    job["pass"] = label.split()[0]
                    out.append(job)
                    new += 1
                if len(items) < 500 or page * 500 >= int(res.get("SearchResultCountAll") or 0):
                    break
                page += 1
        log(f"usajobs [{label}]: {raw} results, {new} new after de-dup")

    for code, name in USAJOBS_SERIES_A.items():
        query(f"A {code} {name}", {"JobCategoryCode": code})
    for code, name in USAJOBS_SERIES_B.items():
        for kw in USAJOBS_KEYWORDS_B:
            query(f"B {code} + {kw}", {"JobCategoryCode": code, "Keyword": kw})
    return out


def _usajob(m):
    d = (m.get("UserArea") or {}).get("Details") or {}
    locs = [p.get("LocationName") or "" for p in m.get("PositionLocation") or []]
    pay = None
    for r in m.get("PositionRemuneration") or []:
        hourly = "hour" in (r.get("Description") or "").lower() or r.get("RateIntervalCode") == "PH"
        try:
            pay = money(float(r.get("MinimumRange") or 0), float(r.get("MaximumRange") or 0),
                        "hour" if hourly else "year")
        except ValueError:
            pass
        if pay:
            break
    sched = " ".join(s.get("Name") or "" for s in m.get("PositionSchedule") or [])
    offering = " ".join(s.get("Name") or "" for s in m.get("PositionOfferingType") or [])
    duties = d.get("MajorDuties")
    desc = "\n".join(x for x in [d.get("JobSummary"),
                                  "\n".join(duties) if isinstance(duties, list) else duties,
                                  m.get("QualificationSummary"), d.get("Requirements")] if x)
    return dict(
        ats="usajobs", company=m.get("DepartmentName") or m.get("OrganizationName") or "US Government",
        title=m.get("PositionTitle") or "", url=m.get("PositionURI"),
        loc=" | ".join(x for x in locs if x),
        remote=any("anywhere in the u" in x.lower() for x in locs) or str(d.get("RemoteIndicator")).lower() == "true",
        country="US", type_raw=(offering + " " + sched).strip(), pay=pay,
        posted=iso_date(m.get("PublicationStartDate")), desc=html_to_text(desc))
