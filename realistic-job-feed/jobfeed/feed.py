"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        # Case-insensitive key on the NORMALISED city, so "Bangalore" and
        # "Bengaluru" (likewise Gurgaon/Gurugram, Delhi/New Delhi,
        # Navi Mumbai/Mumbai) count as the same city. URL tracking params
        # (?utm_*) are ignored entirely: a duplicate is company + title
        # + city, per the docstring. This is what yields 231 deduped /
        # 164 fresher from the 325 raw posts.
        k = (j["company"].strip().lower(), j["title"].strip().lower(), normalize_city(j["city"]).lower())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter the cleaned feed. city is normalised (Bangalore = Bengaluru);
    role_contains is a case-insensitive substring on the title.
    Returns jobs sorted newest first (by posted_on)."""
    if fresher_only:
        base = fresher_feed(jobs)
    else:
        base = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    out = base
    if city:
        want = normalize_city(city)
        out = [j for j in out if j["city"] == want]
    if role_contains:
        q = role_contains.lower()
        out = [j for j in out if q in j["title"].lower()]
    return sorted(out, key=lambda j: j["posted_on"], reverse=True)
