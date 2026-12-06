"""Stage 2: rule-based relevance, level, experience and location filters. No AI."""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

NUM_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
             "eight": 8, "nine": 9, "ten": 10}
STATES = ("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MA MI MN MS MO MT NE NV NH "
          "NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT WA WV WI WY").split()
STATE_RE = re.compile(r"(?<![A-Za-z])(?:" + "|".join(STATES) + r")(?![A-Za-z])")
STATE_NAME_RE = re.compile(r"\b(?:alabama|alaska|arizona|arkansas|california|colorado|connecticut|"
                           r"delaware|florida|georgia|hawaii|idaho|illinois|indiana|iowa|kansas|"
                           r"kentucky|louisiana|maine|massachusetts|michigan|minnesota|mississippi|"
                           r"maryland|missouri|montana|nebraska|nevada|new hampshire|new jersey|new mexico|"
                           r"new york|north carolina|north dakota|ohio|oklahoma|oregon|pennsylvania|"
                           r"rhode island|south carolina|south dakota|tennessee|texas|utah|vermont|"
                           r"virginia|west virginia|washington state|wisconsin|wyoming)\b")
US_RE = re.compile(r"\b(us|usa|u\.s\.a?\.?|united states|nationwide|anywhere in the u)\b", re.I)
FOREIGN_RE = re.compile(
    r"\b(canada|united kingdom|uk|ireland|europe|european union|eu|emea|apac|asia|india|germany|"
    r"france|spain|italy|netherlands|poland|portugal|mexico|brazil|latam|australia|new zealand|"
    r"singapore|japan|china|israel|south africa|nigeria|kenya|philippines|colombia|argentina)\b", re.I)
OK_STATES = {"DC"}  # remote limited to any one state (Maryland, Virginia...) is hidden; US-wide remote stays


def load_keywords(path=ROOT / "keywords.yml"):
    kw = yaml.safe_load(Path(path).read_text())
    kw["_title"] = _terms(kw["title_strong"])
    kw["_desc"] = _terms(kw["description_strong"])
    kw["_sc_title"] = _terms(kw["supply_chain_title"])
    kw["_sc_phr"] = _terms(kw["supply_chain_phrases"])
    kw["_drop"] = _any(kw["drop_title"])
    kw["_drop_senior"] = _any(kw["drop_title_senior"])
    kw["_senior_keep"] = _any(kw["senior_keep_titles"])
    kw["_level"] = _any(kw["level_keep"])
    kw["_mgmt"] = _any(kw["management_titles"])
    kw["_ex_title"] = _any(kw["exclude_title"])
    kw["_ex_desc"] = _any(kw["exclude_description"])
    kw["_license"] = _any(kw["license_required"])
    kw["_mission_level"] = _any(kw.get("mission_level_words") or ["coordinator"])
    kw["_zone"] = [re.compile(z) for z in kw["zone"]]
    return kw


def _pat_str(term):
    body = r"[\s\-]+".join(re.escape(w) for w in term.split())
    pat = r"(?<![A-Za-z0-9])" + body + r"(?:s|es)?(?![A-Za-z0-9])"
    return pat if term.isupper() else f"(?i:{pat})"


def _terms(terms):
    return [(t, re.compile(_pat_str(t))) for t in terms]


def _any(terms):
    return re.compile("|".join(_pat_str(t) for t in terms))


def hits(text, terms):
    return [t for t, p in terms if p.search(text)]


# ---------- boilerplate, experience ----------

HEADING = re.compile(r"^(about (us|the company|the team|[A-Z][\w&.\- ]{0,30})|who we are|our (company|mission|values)|"
                     r"benefits|perks|what we offer|equal opportunity|eeo)\W*$", re.I)


def strip_boilerplate(desc, phrases):
    """Drop 'About us' / EEO / benefits paragraphs. Returns (kept_text, found_any)."""
    cues = re.compile("|".join(re.escape(p) for p in phrases), re.I)
    keep, found, skip_next = [], False, False
    for line in desc.split("\n"):
        if HEADING.match(line) and len(line) < 60:
            found, skip_next = True, True
            continue
        if skip_next:
            skip_next = False
            if not HEADING.match(line):
                found = True
                continue
        if cues.search(line):
            found = True
            continue
        keep.append(line)
    return "\n".join(keep), found


YEARS = re.compile(r"(\d{1,2})\s*(?:\+|plus)?\s*(?:(?:-|–|to)\s*\d{1,2}\s*)?\+?\s*(?:or more\s+)?years?", re.I)
WORDNUM = re.compile(r"\b(" + "|".join(NUM_WORDS) + r")(?=[\s\-]*(?:\+|plus)?\s*years?)", re.I)


def max_years(text):
    """Largest N in 'N+ years ... experience' (ignoring 'preferred' mentions). 0 if none."""
    text = WORDNUM.sub(lambda m: str(NUM_WORDS[m.group(1).lower()]), text)
    best = 0
    for m in YEARS.finditer(text):
        window = text[max(0, m.start() - 80): m.end() + 80].lower()
        if "experience" not in window or re.search(r"prefer|a plus|desired|ideal|nice to have", window):
            continue
        best = max(best, int(m.group(1)))
    return best


# Hourly pay. The pay field is built by fetch.money() from the source data (JSON-LD unitText HOUR,
# USAJobs RateIntervalCode PH, Lever/Ashby interval, Greenhouse amounts under $1,000) and ends in '/hr'.
# For Greenhouse, Lever and Ashby the description text counts too ('$18 per hour', '$20/hr', '$25-$30 hourly').
HOURLY_TEXT = re.compile(
    r"\$\s?\d[\d,]*(?:\.\d+)?\s*(?:(?:-|–|—|to|and)\s*\$?\s?\d[\d,]*(?:\.\d+)?\s*)?"
    r"(?:per\s+hour|an\s+hour|/\s*hours?\b|/\s*hr\b|hourly\b)", re.I)
FEED_SOURCES = {"greenhouse", "lever", "ashby"}


def is_hourly(job):
    pay = job.get("pay") or ""
    if pay.endswith("/hr"):
        return True
    return job.get("ats") in FEED_SOURCES and bool(HOURLY_TEXT.search(job.get("desc") or ""))


def needs_license(text, pat):
    for m in pat.finditer(text):
        window = text[max(0, m.start() - 80): m.end() + 80].lower()
        if not re.search(r"prefer|a plus|desired|ideal|nice to have|or equivalent", window):
            return m.group(0)
    return None


# ---------- location, type ----------

def place(job, kw):
    """Return {'zone': bool, 'remote': bool} if the job is in scope, else None."""
    loc = job.get("loc") or ""
    low = loc.lower()
    in_zone = any(z.search(low) for z in kw["_zone"])
    remote = bool(job.get("remote"))
    if in_zone:
        return {"zone": True, "remote": remote}
    if not remote:
        return None
    country = job.get("country") or ""
    if country and not US_RE.search(country) and not US_RE.search(loc):
        return None
    if FOREIGN_RE.search(loc) and not US_RE.search(loc):
        return None
    states = set(STATE_RE.findall(loc)) | {s for s in STATE_NAME_RE.findall(low)}
    if states and not (states & OK_STATES) and not US_RE.search(loc):
        return None
    return {"zone": False, "remote": True}


def job_type(job):
    t = (job["title"] + " " + (job.get("type_raw") or "")).lower()
    if re.search(r"\bfellow(ship)?\b", t):
        return "Fellowship"
    if re.search(r"\bintern(ship)?s?\b|pathways", t):
        return "Internship"
    if re.search(r"part[\s\-]?time", t):
        return "Part-time"
    if re.search(r"contract|temporary|temp\b", t):
        return "Contract"
    return "Full-time"


# ---------- main entry ----------

def evaluate(job, kw):
    """Return (kept, result). result has 'reason' when dropped, else score/tags/debug."""
    title, desc = job["title"], job.get("desc") or ""
    if kw["_ex_title"].search(title):
        return False, {"reason": "excluded title"}
    if kw["_drop"].search(title):
        return False, {"reason": "level"}
    if kw["_drop_senior"].search(title) and not kw["_senior_keep"].search(title):
        return False, {"reason": "level"}
    if is_hourly(job):
        return False, {"reason": "hourly pay"}
    where = place(job, kw)
    if not where:
        return False, {"reason": "location"}
    text, stripped = strip_boilerplate(desc, kw["boilerplate_phrases"])
    if kw["_ex_desc"].search(text):
        return False, {"reason": "false match"}
    lic = needs_license(text, kw["_license"])
    if lic:
        return False, {"reason": "license"}
    years = max_years(text)
    if years > kw["max_years"]:
        return False, {"reason": "experience"}

    title_hits = hits(title, kw["_title"])
    desc_hits = [h for h in hits(text, kw["_desc"])]
    sc_title = hits(title, kw["_sc_title"])
    sc_phr = hits(text, kw["_sc_phr"])
    level = kw["_level"].search(title)
    need = kw["description_min_terms_stripped"] if stripped else kw["description_min_terms"]

    if kw["_mgmt"].search(title) and not title_hits:
        ok, why = False, "project/program title needs a sustainability term in the title"
    elif sc_title:
        ok = bool(title_hits) or len(sc_phr) >= 2
        why = "supply chain needs sustainability title or 2+ phrases"
    elif title_hits:
        ok, why = True, ""
    elif kw.get("mission_no_title_term") and job.get("mission") and kw["_mission_level"].search(title):
        ok, why = True, ""
    else:
        ok = bool(level) and len(desc_hits) >= need
        why = f"no title term; description terms {len(desc_hits)} < {need} or no level word"
    if not ok:
        return False, {"reason": why}

    debug = {"title": 10 * min(len(title_hits), 2),
             "description": min(len(desc_hits), 5),
             "supply_chain": 2 * min(len(sc_phr), 2) if sc_title else 0,
             "level": 2 if level else 0}
    tags = title_hits + [t for t in desc_hits if t not in title_hits][:4] + \
        [p for p in sc_phr if p not in desc_hits][:3]
    return True, {"score": sum(debug.values()), "tags": tags, "area": where, "type": job_type(job),
                  "text": text, "debug": {**debug, "years_required": years,
                                          "boilerplate_removed": stripped,
                                          "title_hits": title_hits, "desc_hits": desc_hits,
                                          "supply_chain_phrases": sc_phr}}
