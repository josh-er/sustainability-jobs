"""Source: employer sitemap -> job pages -> schema.org JobPosting JSON-LD.

Config-driven: each employer is one entry in the `sitemap:` section of companies.yml.
  - {name: ICF, sitemap: https://careers.icf.com/us/en/sitemap.xml, job_url: '/job/'}
`job_url` is a regex; only sitemap URLs matching it are fetched as job pages.

Rules: at most 1 request per second per host, real User-Agent, robots.txt honored, a host is
stopped at its first HTTP 429 (and recorded). Each page is fetched once, then cached by URL and
sitemap lastmod (re-fetched when lastmod changes or after 7 days). A job disappears when its URL
leaves the sitemap. Output rows have the same shape as the other sources (see fetch.py).
"""
import hashlib
import html as htmllib
import json
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone

import fetch
from fetch import ROOT, UA, html_to_text, iso_date, money

PAGE_TTL = 7 * 24 * 3600      # every page is re-fetched at least weekly (see _ttl: staggered over days 4-7)
SITEMAP_TTL = 6 * 3600
HOST_GAP = 1.0                # seconds between requests to one host
# Own folder, so the workflow can cache it separately from the feed cache and save it even on a failed run.
PAGE_CACHE = ROOT / ".cache-sitemap"

_gap_lock = threading.Lock()
_next_at = {}
_robots = {}
_stopped = {}                 # host -> reason (first 429)


class Blocked(Exception):
    """Request not made or not allowed (robots.txt, host stopped after a 429)."""


class Gone(Exception):
    """HTTP 404 / 410: the page left the site even though the sitemap still lists it."""


# ---------- polite HTTP ----------

def _wait(host):
    with _gap_lock:
        now = time.monotonic()
        at = max(now, _next_at.get(host, 0))
        _next_at[host] = at + HOST_GAP
    if at > now:
        time.sleep(at - now)


def ascii_url(url):
    """Sitemap URLs can hold spaces and non-ASCII characters; percent-encode them (keep existing %XX)."""
    return urllib.parse.quote(url, safe=":/?&=%#@!$'()*+,;~[]")


def _http(url, accept="*/*"):
    host = urllib.parse.urlsplit(url).netloc
    if host in _stopped:
        raise Blocked(f"host stopped: {_stopped[host]}")
    req = urllib.request.Request(ascii_url(url), headers={"User-Agent": UA, "Accept": accept})
    for attempt in range(2):
        _wait(host)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 429:
                _stopped[host] = f"HTTP 429 on {url}"
                raise Blocked(_stopped[host])
            if e.code in (404, 410):
                raise Gone(url)
            if e.code not in (500, 502, 503, 504) or attempt:
                raise RuntimeError(f"{url}: HTTP {e.code}")
        except Exception as e:
            if attempt:
                raise RuntimeError(f"{url}: {e!r}")
        time.sleep(2)


def robots_allows(url):
    host = urllib.parse.urlsplit(url).netloc
    rp = _robots.get(host)
    if rp is None:
        rp = urllib.robotparser.RobotFileParser()
        try:
            rp.parse(_http(f"https://{host}/robots.txt").splitlines())
        except Gone:
            rp.parse([])          # no robots.txt: everything allowed
        # any other failure (including a 429) propagates: do not crawl blind
        _robots[host] = rp
    return rp.can_fetch(UA, url)


# ---------- sitemap ----------

def parse_sitemap(xml_text):
    """-> ([(url, lastmod or None)], [child sitemap urls])"""
    root = ET.fromstring(xml_text.strip())
    ns = lambda tag: tag.rsplit("}", 1)[-1]
    urls, children = [], []
    for node in root:
        loc = lastmod = None
        for c in node:
            if ns(c.tag) == "loc":
                loc = (c.text or "").strip()
            elif ns(c.tag) == "lastmod":
                lastmod = (c.text or "").strip() or None
        if not loc:
            continue
        if ns(node.tag) == "sitemap":
            children.append(loc)
        else:
            urls.append((loc, lastmod))
    return urls, children


def job_urls(sitemap_url, pattern, depth=0):
    if not robots_allows(sitemap_url):
        raise Blocked(f"robots.txt disallows {sitemap_url}")
    urls, children = parse_sitemap(_http(sitemap_url, "application/xml,text/xml"))
    if depth < 2:
        for child in children:
            urls += job_urls(child, pattern, depth + 1)
    rx = re.compile(pattern)
    seen, out = set(), []
    for u, lm in urls:
        if rx.search(u) and u not in seen:
            seen.add(u)
            out.append((u, lm))
    return out


# ---------- JSON-LD parsing ----------

LD_RE = re.compile(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', re.S | re.I)
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.S | re.I)


def find_posting(page_html):
    """First schema.org JobPosting in the page's JSON-LD blocks (handles @graph and lists), or None."""
    def walk(node):
        if isinstance(node, list):
            for n in node:
                r = walk(n)
                if r:
                    return r
        elif isinstance(node, dict):
            t = node.get("@type")
            if t == "JobPosting" or (isinstance(t, list) and "JobPosting" in t):
                return node
            return walk(node.get("@graph") or [])
        return None
    for m in LD_RE.finditer(page_html):
        try:
            r = walk(json.loads(m.group(1).strip()))
        except ValueError:
            continue
        if r:
            return r
    return None


def _s(v):
    return v.strip() if isinstance(v, str) else ""


def _unavailable(v):
    return not v or v.strip().upper() in ("UNAVAILABLE", "N/A", "NONE", "NULL")


REGION_ABBR = {"district of columbia": "DC", "virginia": "VA", "maryland": "MD"}  # others stay as written


def place_string(p):
    """One schema.org Place / PostalAddress / string -> 'City, ST' (empty if unusable)."""
    if isinstance(p, str):
        return "" if _unavailable(p) else p.strip()
    if not isinstance(p, dict):
        return ""
    a = p.get("address", p)
    if isinstance(a, str):
        return "" if _unavailable(a) else a.strip()
    if not isinstance(a, dict):
        return ""
    parts = []
    for k in ("addressLocality", "addressRegion"):
        v = _s(a.get(k))
        if not _unavailable(v):
            parts.append(REGION_ABBR.get(v.lower(), v) if k == "addressRegion" else v)
    if not parts:
        country = a.get("addressCountry")
        country = country.get("name") if isinstance(country, dict) else country
        v = _s(country)
        if not _unavailable(v) and v.upper() not in ("US", "USA", "UNITED STATES", "UNITED STATES OF AMERICA"):
            parts.append(v)       # a foreign country alone is still informative (it will be filtered)
    return ", ".join(parts)


def _as_list(v):
    return v if isinstance(v, list) else ([] if v in (None, "") else [v])


def pay_string(posting):
    """baseSalary (MonetaryAmount / QuantitativeValue) -> '$82k-$97k/yr', else None.
    Some iCIMS pages put the pay sentence in salaryCurrency; read '$X to $Y' from it as a fallback."""
    bs = posting.get("baseSalary")
    if isinstance(bs, dict):
        cur = bs.get("currency") or posting.get("salaryCurrency")
        val = bs.get("value", bs)
        if isinstance(val, dict):
            lo, hi = val.get("minValue"), val.get("maxValue")
            if lo is None and hi is None and val.get("value") is not None:
                lo = hi = val["value"]
            unit = str(val.get("unitText") or "YEAR").upper()
            try:
                return money(float(lo or 0), float(hi or 0), "hour" if "HOUR" in unit else "year",
                             cur if isinstance(cur, str) and len(cur) == 3 else "USD")
            except (TypeError, ValueError):
                pass
    sc = posting.get("salaryCurrency")
    if isinstance(sc, str) and len(sc) > 3:
        m = re.search(r"\$\s?([\d,]+(?:\.\d+)?)\s*(?:k\b)?\s*(?:to|-|–|and)\s*\$?\s?([\d,]+(?:\.\d+)?)", sc)
        if m:
            lo, hi = (float(x.replace(",", "")) for x in m.groups())
            return money(lo, hi, "hour" if re.search(r"hour|/hr", sc, re.I) else "year")
    return None


REMOTE_TEXT = re.compile(
    r"(?<![A-Za-z])(remote|telework|telecommut\w*|work(?:ing)? from home)(?![A-Za-z])", re.I)  # also "Remote_VA"
REMOTE_DESC = re.compile(
    r"(fully|100%|100 percent|completely)\s+remote|remote\s*(?:position|role|opportunity|eligible|-eligible)|"
    r"this (?:is a |position is |role is )?remote|work(?:s)? remotely|(?:us|u\.s\.)[\s\-]*remote|remote[\s\-]*\(?(?:us|u\.s\.)", re.I)
US_WORD = re.compile(r"\b(us|usa|u\.s\.a?\.?|united states|nationwide)\b", re.I)


def _html_fallback_location(page_html):
    """iCIMS pages: 'Job Location(s)' label text (US-VA-Richmond) or '<title>... Careers at X'."""
    text = re.sub(r"<script.*?</script>|<style.*?</style>", "", page_html, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", "\n", text)
    text = htmllib.unescape(text)
    m = re.search(r"Job Locations?\s*\n\s*([^\n]{2,200})", text)
    cand = []
    if m:
        cand.append(m.group(1).strip())
    t = TITLE_RE.search(page_html)
    if t:
        m2 = re.search(r"Careers at\s+(.+?)\s*$", htmllib.unescape(t.group(1)).strip())
        if m2:
            cand.append(m2.group(1).strip())
    out = []
    for c in cand:
        m3 = re.fullmatch(r"([A-Z]{2})-([A-Z]{2})-(.+)", c)       # US-VA-Richmond
        if m3:
            c = f"{m3.group(3).replace('-', ' ')}, {m3.group(2)}"
        elif re.fullmatch(r"[A-Z]{2}", c) or re.fullmatch(r"(?i)any .* office|unavailable|multiple locations", c):
            continue                                              # country code alone / non-place
        if c and not _unavailable(c):
            out.append(c)
    return out


def parse_page(page_html, url, employer):
    """Page HTML -> normalized job dict (fetch.py shape) or None if there is no JobPosting.
    Never raises on missing fields."""
    p = find_posting(page_html)
    if not p:
        return None
    title = html_to_text(htmllib.unescape(_s(p.get("title")))).replace("\n", " ").strip()
    org = p.get("hiringOrganization")
    org = org.get("name") if isinstance(org, dict) else org
    desc = html_to_text(_s(p.get("description")))

    # location
    places = [place_string(x) for x in _as_list(p.get("jobLocation"))]
    places = [x for x in dict.fromkeys(places) if x]
    loc_type = " ".join(str(x) for x in _as_list(p.get("jobLocationType"))).upper()
    applicant = []
    for a in _as_list(p.get("applicantLocationRequirements")):
        applicant.append(_s(a.get("name")) if isinstance(a, dict) else _s(a))
    applicant = [a for a in applicant if a]
    html_locs = [] if places else _html_fallback_location(page_html)
    loc_text = "; ".join(places) or "; ".join(html_locs)

    remote = ("TELECOMMUTE" in loc_type or bool(REMOTE_TEXT.search(loc_text))
              or bool(REMOTE_TEXT.search(title)) or bool(REMOTE_DESC.search(desc[:3000])))
    us_hint = " ".join([loc_text, title, " ".join(applicant)])
    loc = loc_text
    if applicant:
        loc = (loc + "; " if loc else "") + "; ".join(applicant)
    if remote and US_WORD.search(us_hint) and not US_WORD.search(loc):
        loc = (loc + "; " if loc else "") + "United States"
    if remote and not loc:
        loc = ""               # location unknown: the caller hides the job and logs it

    exp = None
    vt = _s(p.get("validThrough"))
    if vt:
        exp = iso_date(vt)

    emp_type = " ".join(str(x) for x in _as_list(p.get("employmentType"))).replace("_", " ").lower()
    return dict(
        ats="sitemap", company=employer, title=title, url=url, loc=loc, remote=remote,
        country=None, type_raw=emp_type or None, pay=pay_string(p),
        posted=iso_date(p.get("datePosted")), desc=desc, valid_through=exp, org_name=org)


# ---------- cache + driver ----------

def _cache_path(url):
    return PAGE_CACHE / (hashlib.sha1(url.encode()).hexdigest() + ".json")


def _ttl(url):
    """Weekly refetch, staggered per URL (4 to 7 days) so a whole employer is not re-crawled on one day."""
    return PAGE_TTL - (int(hashlib.sha1(url.encode()).hexdigest()[:4], 16) % 4) * 24 * 3600


def prune(keep_urls):
    """Delete cached pages whose URL left every sitemap."""
    keep = {_cache_path(u).name for u in keep_urls}
    for f in PAGE_CACHE.glob("*.json") if PAGE_CACHE.exists() else []:
        if f.name not in keep:
            f.unlink()


def _load(url):
    try:
        return json.loads(_cache_path(url).read_text())
    except (OSError, ValueError):
        return None


def _save(url, rec):
    PAGE_CACHE.mkdir(parents=True, exist_ok=True)
    _cache_path(url).write_text(json.dumps(rec, ensure_ascii=False))


def fetch_employer(entry, log=print, now=None):
    """-> (jobs, stats, drops). stats: sitemap_urls, job_urls, fetched, cached, gone, errors, notes."""
    now = now or time.time()
    name, pattern = entry["name"], entry.get("job_url", r"/jobs?/")
    st = dict(employer=name, urls=0, fetched=0, cached=0, gone=0, errors=0, no_posting=0, notes=[])
    drops, jobs = [], []
    try:
        urls = job_urls(entry["sitemap"], pattern)
    except Exception as e:
        st["errors"] += 1
        st["notes"].append(f"sitemap failed: {e}")
        return jobs, st, drops
    st["urls"] = len(urls)
    st["_urls"] = [u for u, _ in urls]
    for url, lastmod in urls:
        rec = _load(url)
        fresh = rec and rec.get("lastmod") == lastmod and now - rec.get("fetched_at", 0) < _ttl(url)
        if not fresh:
            try:
                if not robots_allows(url):
                    st["errors"] += 1
                    st["notes"].append(f"robots disallows {url}")
                    continue
                page = _http(url, "text/html")
                job = parse_page(page, url, name)
                rec = dict(url=url, lastmod=lastmod, fetched_at=now, job=job)
                _save(url, rec)
                st["fetched"] += 1
            except Gone:
                st["gone"] += 1
                continue
            except Blocked as e:
                st["errors"] += 1
                if "429" in str(e) and not any("429" in n for n in st["notes"]):
                    st["notes"].append(str(e))
                continue
            except Exception as e:
                st["errors"] += 1
                if len(st["notes"]) < 5:
                    st["notes"].append(str(e))
                continue
        else:
            st["cached"] += 1
        job = rec.get("job")
        if not job:
            st["no_posting"] += 1
            drops.append(f"no JobPosting JSON-LD | {url}")
            continue
        if job.get("valid_through") and job["valid_through"] < date.today().isoformat():
            drops.append(f"expired {job['valid_through']} | {job['title'][:60]}")
            continue
        if not job["loc"].strip():
            drops.append(f"location unknown | {name} | {job['title'][:70]} | {url}")
            continue
        jobs.append(job)
    return jobs, st, drops


def fetch_all(entries, log=print):
    """Run every configured employer (hosts in parallel, 1 request/second each).
    -> (jobs, stats list, drops, stopped hosts)"""
    import concurrent.futures as cf
    results = []
    with cf.ThreadPoolExecutor(max(1, min(len(entries), 6))) as ex:
        for res in ex.map(lambda e: fetch_employer(e, log), entries):
            results.append(res)
    if all(r[1]["urls"] for r in results):      # only prune when every sitemap was read
        prune([u for r in results for u in r[1]["_urls"]])
    jobs = [j for r in results for j in r[0]]
    stats = [r[1] for r in results]
    drops = [d for r in results for d in r[2]]
    return jobs, stats, drops, dict(_stopped)
