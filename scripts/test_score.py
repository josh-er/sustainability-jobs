"""Rule tests. Run: python scripts/test_score.py   (exits non-zero on any failure)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402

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
    ("intern remote", J("Sustainability Intern", "Remote", remote=True), True),
    # Change A: her rules
    ("A1 Maryland-only hidden", J("Environmental Specialist", "College Park, MD"), False),
    ("A1 Maryland + Virginia kept", J("Environmental Specialist", "Manassas, VA; Rockville, MD"), True),
    ("A1 remote limited to Maryland hidden", J("Sustainability Analyst", "Remote - Maryland", remote=True), False),
    ("A1 US-wide remote kept", J("Sustainability Analyst", "Remote - US", remote=True), True),
    ("A2 engineer hidden", J("Commissioning Engineer, Renewables", "Remote - US", remote=True), False),
    ("A2 engineering hidden", J("Sustainability Engineering Analyst"), False),
    ("A3 attorney hidden", J("Trial Attorney - Environmental Defense Section"), False),
    ("A4 inspector hidden", J("Virginia State Safety & Emissions Inspector", "Springfield, VA"), False),
    ("A4 emissions still strong elsewhere", J("Emissions Reduction Analyst"), True),
]

bad = 0
for name, job, want in CASES:
    got, res = score.evaluate(job, kw)
    if got != want:
        bad += 1
        print(f"FAIL {name}: expected {want}, got {got} ({res.get('reason')})")
print(f"{len(CASES) - bad}/{len(CASES)} passed")
sys.exit(1 if bad else 0)
