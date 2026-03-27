"""
Job data collection — 5 source layers.
Each layer returns a list of raw job dicts in the standard format.
"""

import os
import re
import time
import httpx
import requests
from datetime import datetime, timezone, timedelta
from bs4 import BeautifulSoup
from config import (
    JOB_TITLES_EN, JOB_TITLES_DE, ATS_COMPANIES,
    GAMBLING_COMPANIES, AGENCY_KEYWORDS, AGENCY_DOMAINS, AGENCY_COMPANY_NAMES,
    REMOTE_KEYWORDS, HYBRID_KEYWORDS, ONSITE_KEYWORDS,
    MIN_SALARY_EUR, CANDIDATE_PROFILE
)
from database import make_job_hash


# ── HELPERS ─────────────────────────────────────────────────────────────────

def detect_work_mode(text: str) -> str:
    t = text.lower()
    if any(k in t for k in REMOTE_KEYWORDS):
        return "remote"
    if any(k in t for k in HYBRID_KEYWORDS):
        return "hybrid"
    if any(k in t for k in ONSITE_KEYWORDS):
        return "onsite"
    return "unknown"


def is_gambling(company: str, description: str = "") -> bool:
    text = (company + " " + description).lower()
    return any(g in text for g in GAMBLING_COMPANIES)


def is_agency(title: str, description: str, url: str, company: str = "") -> bool:
    text = (title + " " + description).lower()
    if any(k in text for k in AGENCY_KEYWORDS):
        return True
    for domain in AGENCY_DOMAINS:
        if domain in url.lower():
            return True
    # Check company name against known agency names
    company_lower = company.lower()
    if any(a in company_lower for a in AGENCY_COMPANY_NAMES):
        return True
    return False


def assign_tier(location: str, work_mode: str) -> tuple[int, str]:
    loc = location.lower()
    bavaria_cities = ["munich", "münchen", "ingolstadt", "nuremberg", "nürnberg",
                      "augsburg", "regensburg", "erlangen", "landshut", "bavaria", "bayern"]
    germany_cities = ["berlin", "frankfurt", "hamburg", "stuttgart", "cologne", "köln",
                      "düsseldorf", "leipzig", "dresden", "bonn", "hannover", "germany", "deutschland"]
    dach = ["austria", "österreich", "vienna", "wien", "switzerland", "schweiz",
            "zurich", "zürich", "basel", "bern", "graz"]
    eu = ["netherlands", "amsterdam", "ireland", "dublin", "france", "paris",
          "poland", "warsaw", "czech", "prague", "sweden", "stockholm",
          "finland", "helsinki", "denmark", "copenhagen", "belgium", "brussels"]
    uk_nordic = ["united kingdom", "london", "norway", "oslo", "uk"]

    if any(c in loc for c in bavaria_cities):
        return 1, "Bavaria"
    if any(c in loc for c in germany_cities):
        return 2, "Germany"
    if any(c in loc for c in dach):
        return 3, "DACH"
    if any(c in loc for c in eu):
        return 4, "EU"
    if any(c in loc for c in uk_nordic):
        return 5, "Europe"
    if work_mode == "remote":
        return 6, "Worldwide Remote"
    return 6, "Worldwide Remote"


def extract_salary(text: str) -> tuple[int | None, int | None, str]:
    """Extract min/max salary from text. Returns (min, max, display_text)."""
    if not text:
        return None, None, ""
    # Match patterns like €80,000, EUR 80k, 80.000 €, $100,000
    patterns = [
        r'(?:EUR?|€|\$|CHF|GBP)\s*(\d[\d,\.]+)\s*(?:k|K)?',
        r'(\d[\d,\.]+)\s*(?:k|K)?\s*(?:EUR?|€)',
    ]
    amounts = []
    for p in patterns:
        for m in re.finditer(p, text, re.IGNORECASE):
            raw = m.group(1).replace(",", "").replace(".", "")
            val = int(raw)
            if "k" in text[m.start():m.start()+20].lower():
                val *= 1000
            if 20000 < val < 500000:
                amounts.append(val)
    if not amounts:
        return None, None, text[:100]
    amounts.sort()
    return amounts[0], amounts[-1], text[:100]


def make_job(raw: dict) -> dict:
    """Normalise a raw job dict into the standard DB schema."""
    title = raw.get("title", "").strip()
    company = raw.get("company", "").strip()
    url = raw.get("url", raw.get("apply_url", "")).strip()
    description = raw.get("description", raw.get("snippet", "")).strip()
    location = raw.get("location", "").strip()
    work_mode = detect_work_mode(description + " " + location + " " + title)
    if raw.get("work_mode"):
        work_mode = raw["work_mode"]

    sal_min, sal_max, sal_text = extract_salary(
        raw.get("salary", "") or raw.get("salary_text", "")
    )

    tier, tier_label = assign_tier(location, work_mode)
    commutable = tier == 1  # Bavaria jobs considered commutable from Ingolstadt

    return {
        "job_hash": make_job_hash(title, company, url),
        "title": title,
        "company": company,
        "company_full": raw.get("company_full", company),
        "location": location,
        "country": raw.get("country", ""),
        "work_mode": work_mode,
        "employment_type": raw.get("employment_type", "permanent"),
        "company_size": raw.get("company_size", ""),
        "salary_text": sal_text or raw.get("salary", ""),
        "salary_min": sal_min,
        "salary_max": sal_max,
        "match_score": 0.0,  # filled by scorer
        "why_apply": "",
        "watch_out": "",
        "apply_url": url,
        "ats_type": raw.get("ats_type", raw.get("source", "")),
        "source": raw.get("source", ""),
        "tier": tier,
        "tier_label": tier_label,
        "stack": raw.get("stack", []),
        "language_requirement": raw.get("language", ""),
        "ai_bonus": any(k in description.lower() for k in ["rag", "llm", "mcp", "azure openai", "langchain", "agentic"]),
        "sap_bonus": any(k in description.lower() for k in ["sap", "sap business one"]),
        "commutable": commutable,
        "flags": raw.get("flags", []),
        "is_gambling": is_gambling(company, description),
        "is_agency": is_agency(title, description, url, company),
        "requires_german_b2": any(k in description.lower() for k in
                                   ["fließende deutschkenntnisse", "verhandlungssicheres deutsch", "c1 deutsch"]),
        "posted_date": raw.get("posted_date"),
        "fetched_date": datetime.now(timezone.utc).isoformat(),
    }


# ── LAYER 1: JSEARCH (RapidAPI) ─────────────────────────────────────────────

def fetch_jsearch() -> list[dict]:
    """
    Aggregates LinkedIn, Indeed, Glassdoor, Google Jobs + 15 more.
    Uses broad searches to minimise API calls and avoid timeouts.
    """
    key = os.environ.get("RAPIDAPI_KEY", "")
    if not key:
        print("  [JSearch] Skipping — no RAPIDAPI_KEY set")
        return []

    jobs = []
    headers = {
        "X-RapidAPI-Key": key,
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
    }

    # Broad queries — fewer calls, more results per call
    # Each query fetches up to 10 results across all matching jobs
    queries = [
        ".NET developer Germany",
        "C# full stack developer Germany",
        "senior software engineer .NET remote Europe",
        "technical lead .NET Germany",
        "AI engineer .NET Germany",
    ]

    def parse_item(item):
        city = item.get("job_city") or ""
        country = item.get("job_country") or ""
        location = f"{city}, {country}".strip(", ")
        sal_min = item.get("job_min_salary") or ""
        sal_max = item.get("job_max_salary") or ""
        salary = f"{sal_min} - {sal_max}".strip(" -") if (sal_min or sal_max) else ""
        return {
            "title": item.get("job_title", ""),
            "company": item.get("employer_name", ""),
            "location": location,
            "description": (item.get("job_description") or "")[:2000],
            "url": item.get("job_apply_link") or item.get("job_google_link") or "",
            "salary": salary,
            "work_mode": "remote" if item.get("job_is_remote") else "",
            "employment_type": (item.get("job_employment_type") or "FULLTIME").lower(),
            "posted_date": item.get("job_posted_at_datetime_utc") or "",
            "source": "jsearch",
            "ats_type": "jsearch",
        }

    for query in queries:
        try:
            print(f"  [JSearch] Searching: '{query}'")
            resp = requests.get(
                "https://jsearch.p.rapidapi.com/search",
                headers=headers,
                params={
                    "query": query,
                    "num_pages": "1",
                    "date_posted": "week",
                    "employment_types": "FULLTIME,CONTRACTOR",
                    "num_jobs": "10",
                },
                timeout=45
            )
            if resp.status_code == 200:
                data = resp.json().get("data", [])
                for item in data:
                    jobs.append(parse_item(item))
                print(f"    → {len(data)} results")
            elif resp.status_code in (401, 403):
                print(f"  [JSearch] Auth error ({resp.status_code}) — check RAPIDAPI_KEY in .env")
                return []
            else:
                print(f"  [JSearch] HTTP {resp.status_code} for '{query}'")
            time.sleep(1)  # be polite between calls
        except requests.exceptions.Timeout:
            print(f"  [JSearch] Timeout on '{query}' — skipping this query")
            time.sleep(2)
        except Exception as e:
            print(f"  [JSearch] Error on '{query}': {e}")

    print(f"  [JSearch] Fetched {len(jobs)} raw jobs")
    return [make_job(j) for j in jobs]


# ── LAYER 2: ADZUNA (free EU API) ──────────────────────────────────────────

def fetch_adzuna() -> list[dict]:
    """
    Native EU coverage: Germany, Austria, Switzerland, Netherlands, UK, France + more.
    100% free API.
    """
    app_id = os.environ.get("ADZUNA_APP_ID", "")
    app_key = os.environ.get("ADZUNA_APP_KEY", "")
    if not app_id or not app_key:
        print("  [Adzuna] Skipping — no ADZUNA_APP_ID or ADZUNA_APP_KEY set")
        return []

    jobs = []
    country_configs = [
        ("de", "Germany"),
        ("at", "Austria"),
        ("ch", "Switzerland"),
        ("nl", "Netherlands"),
        ("gb", "United Kingdom"),
    ]

    search_terms = [
        "senior .net developer", "c# full stack", "technical lead .net",
        "senior angular developer", "ai engineer .net", "software engineer c#"
    ]

    for country_code, country_name in country_configs:
        for term in search_terms[:3]:  # limit per country to manage rate
            try:
                resp = requests.get(
                    f"https://api.adzuna.com/v1/api/jobs/{country_code}/search/1",
                    params={
                        "app_id": app_id,
                        "app_key": app_key,
                        "what": term,
                        "max_days_old": 7,
                        "results_per_page": 20,
                        "content-type": "application/json",
                    },
                    timeout=15
                )
                if resp.status_code == 200:
                    for item in resp.json().get("results", []):
                        jobs.append({
                            "title": item.get("title", ""),
                            "company": item.get("company", {}).get("display_name", ""),
                            "location": item.get("location", {}).get("display_name", ""),
                            "description": item.get("description", "")[:2000],
                            "url": item.get("redirect_url", ""),
                            "salary": f"£{item.get('salary_min','')} - £{item.get('salary_max','')}",
                            "country": country_code,
                            "posted_date": item.get("created", ""),
                            "source": "adzuna",
                            "ats_type": "adzuna",
                        })
                time.sleep(0.5)
            except Exception as e:
                print(f"  [Adzuna] Error for {country_code}/{term}: {e}")

    print(f"  [Adzuna] Fetched {len(jobs)} raw jobs")
    return [make_job(j) for j in jobs]


# ── LAYER 3: BUNDESAGENTUR FÜR ARBEIT (German Federal Employment Agency) ────

def fetch_bundesagentur() -> list[dict]:
    """
    Official German government job API. No key needed.
    Returns only real employer postings — zero agency spam by law.
    """
    jobs = []
    base_url = "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v4/jobs"
    headers = {"X-API-Key": "jobboerse-jobsuche"}

    search_terms = [
        ".NET Entwickler", "C# Entwickler", "Full Stack Entwickler",
        "Technical Lead Software", "Senior Softwareentwickler",
        "Angular Entwickler", "KI Entwickler"
    ]

    for term in search_terms:
        try:
            params = {
                "was": term,
                "wo": "Deutschland",
                "umkreis": "200",
                "veroeffentlichtseit": 7,
                "arbeitszeit": "vz",  # Vollzeit (full-time)
                "page": 0,
                "size": 25,
            }
            resp = requests.get(base_url, headers=headers, params=params, timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                for item in data.get("stellenangebote", []):
                    jobs.append({
                        "title": item.get("titel", ""),
                        "company": item.get("arbeitgeber", ""),
                        "location": item.get("arbeitsort", {}).get("ort", "") + ", Germany",
                        "description": item.get("stellenbeschreibung", "")[:2000],
                        "url": f"https://www.arbeitsagentur.de/jobsuche/jobdetail/{item.get('hashId', '')}",
                        "country": "de",
                        "posted_date": item.get("eintrittsdatum", ""),
                        "source": "bundesagentur",
                        "ats_type": "bundesagentur",
                    })
            time.sleep(0.5)
        except Exception as e:
            print(f"  [BA API] Error for '{term}': {e}")

    print(f"  [Bundesagentur] Fetched {len(jobs)} raw jobs")
    return [make_job(j) for j in jobs]


# ── LAYER 4: ATS DIRECT LOOP (Greenhouse + Lever + Personio) ────────────────

def fetch_ats_loop() -> list[dict]:
    """
    Polls 300 target companies directly via their public ATS endpoints.
    Greenhouse: boards.greenhouse.io/{slug}/jobs.json
    Lever: api.lever.co/v0/postings/{slug}
    Personio: {slug}.jobs.personio.de/api/jobs
    Guaranteed direct-hire — zero agency contamination.
    """
    jobs = []

    # Keywords to filter for relevant jobs (don't download ALL roles)
    relevant_keywords = [
        ".net", "c#", "angular", "full stack", "technical lead", "tech lead",
        "software engineer", "ai engineer", "llm", "react", "typescript",
        "frontend", "backend", "platform engineer", "architect"
    ]

    def is_relevant(title: str) -> bool:
        t = title.lower()
        return any(k in t for k in relevant_keywords)

    for company in ATS_COMPANIES:
        slug = company["slug"]
        ats = company["ats"]
        name = company["name"]
        tier = company.get("tier", 6)

        try:
            if ats == "greenhouse":
                url = f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs"
                resp = requests.get(url, timeout=10)
                if resp.status_code == 200:
                    for item in resp.json().get("jobs", []):
                        if not is_relevant(item.get("title", "")):
                            continue
                        loc = item.get("location", {})
                        location = loc.get("name", "") if isinstance(loc, dict) else str(loc)
                        jobs.append({
                            "title": item.get("title", ""),
                            "company": name,
                            "company_full": name,
                            "location": location or f"Remote / {name}",
                            "description": "",  # fetch separately if needed
                            "url": item.get("absolute_url", ""),
                            "posted_date": item.get("updated_at", ""),
                            "source": "ats_greenhouse",
                            "ats_type": "greenhouse",
                            "tier": tier,
                        })

            elif ats == "lever":
                url = f"https://api.lever.co/v0/postings/{slug}?mode=json"
                resp = requests.get(url, timeout=10)
                if resp.status_code == 200:
                    for item in resp.json():
                        if not is_relevant(item.get("text", "")):
                            continue
                        jobs.append({
                            "title": item.get("text", ""),
                            "company": name,
                            "company_full": name,
                            "location": item.get("categories", {}).get("location", "Remote"),
                            "description": item.get("descriptionPlain", "")[:2000],
                            "url": item.get("hostedUrl", ""),
                            "work_mode": "remote" if "remote" in item.get("text", "").lower() else "",
                            "posted_date": "",
                            "source": "ats_lever",
                            "ats_type": "lever",
                            "tier": tier,
                        })

            elif ats == "personio":
                url = f"https://{slug}.jobs.personio.de/api/jobs"
                resp = requests.get(url, timeout=10)
                if resp.status_code == 200:
                    for item in resp.json():
                        title = item.get("name", item.get("title", ""))
                        if not is_relevant(title):
                            continue
                        jobs.append({
                            "title": title,
                            "company": name,
                            "company_full": name,
                            "location": item.get("office", "") + ", Germany",
                            "description": "",
                            "url": f"https://{slug}.jobs.personio.de/job/{item.get('id', '')}",
                            "posted_date": item.get("created_at", ""),
                            "source": "ats_personio",
                            "ats_type": "personio",
                            "tier": tier,
                        })

            time.sleep(0.1)  # be polite

        except Exception as e:
            pass  # silently skip failed companies

    print(f"  [ATS Loop] Fetched {len(jobs)} relevant jobs from {len(ATS_COMPANIES)} companies")
    return [make_job(j) for j in jobs]


# ── LAYER 5: APIFY (niche DACH boards) ──────────────────────────────────────

def fetch_apify() -> list[dict]:
    """
    Uses Apify cloud actors for boards with no public API:
    Xing, GermanTechJobs, Instaffo, heise-jobs, WeAreDevelopers, etc.
    """
    token = os.environ.get("APIFY_TOKEN", "")
    if not token:
        print("  [Apify] Skipping — no APIFY_TOKEN set")
        return []

    from apify_client import ApifyClient
    client = ApifyClient(token)
    jobs = []

    # Apify actor configurations for each niche board
    actors = [
        {
            "actor_id": "drobnikj/crawler-google-places",  # placeholder — use real actor IDs
            "name": "arbeitnow",
            "input": {
                "startUrls": [{"url": "https://arbeitnow.com/jobs?search=.net+developer&remote=true"}],
                "maxPagesPerCrawl": 3,
            }
        },
    ]

    # Note: In production, replace with actual Apify actor IDs for each board.
    # Recommended actors from Apify store:
    # - GermanTechJobs: build a custom actor or use web scraper
    # - Xing Jobs: "xing-jobs-scraper" or custom
    # - remoteok.com: has a public JSON API at remoteok.com/remote-jobs.json (free, no actor needed)

    # remoteok.com — free public JSON, no Apify needed
    try:
        resp = requests.get(
            "https://remoteok.com/remote-jobs.json",
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=15
        )
        if resp.status_code == 200:
            data = resp.json()
            if isinstance(data, list) and data:
                data = data[1:]  # first item is metadata
            relevant_tags = {".net", "c#", "angular", "react", "typescript", "fullstack", "ai"}
            for item in data[:100]:
                tags = [t.lower() for t in item.get("tags", [])]
                if not any(tag in relevant_tags for tag in tags):
                    continue
                jobs.append({
                    "title": item.get("position", ""),
                    "company": item.get("company", ""),
                    "location": "Remote",
                    "description": item.get("description", "")[:2000],
                    "url": item.get("url", ""),
                    "work_mode": "remote",
                    "salary": item.get("salary", ""),
                    "stack": [t for t in tags if t in relevant_tags],
                    "posted_date": item.get("date", ""),
                    "source": "remoteok",
                    "ats_type": "remoteok",
                })
    except Exception as e:
        print(f"  [Apify/remoteok] Error: {e}")

    print(f"  [Apify/niche] Fetched {len(jobs)} raw jobs")
    return [make_job(j) for j in jobs]


# ── MAIN FETCH ORCHESTRATOR ──────────────────────────────────────────────────

def fetch_all_jobs() -> tuple[list[dict], dict]:
    """
    Run all 5 layers and combine results.
    Returns (all_jobs, source_stats).
    """
    print("\n🔍 Starting job fetch from all sources...")
    all_jobs = []
    stats = {}

    sources = [
        ("JSearch (LinkedIn/Indeed/Glassdoor/+15)", fetch_jsearch),
        ("Adzuna (Germany/Austria/Switzerland/EU)", fetch_adzuna),
        ("Bundesagentur für Arbeit (Germany official)", fetch_bundesagentur),
        ("ATS Direct Loop (300 target companies)", fetch_ats_loop),
        ("Apify + remoteok (niche boards)", fetch_apify),
    ]

    for name, fn in sources:
        print(f"\n→ {name}")
        try:
            results = fn()
            stats[name] = len(results)
            all_jobs.extend(results)
            print(f"  ✓ {len(results)} jobs fetched")
        except Exception as e:
            print(f"  ✗ Failed: {e}")
            stats[name] = 0

    print(f"\n📦 Total raw jobs collected: {len(all_jobs)}")
    return all_jobs, stats


def apply_hard_filters(jobs: list[dict]) -> list[dict]:
    """
    Apply all hard filters before sending to Claude.
    These filters require no AI — pure rule-based.
    """
    filtered = []
    reasons = {"gambling": 0, "agency": 0, "onsite": 0, "german_b2": 0, "duplicate_title": 0}

    seen_hashes = set()
    for j in jobs:
        h = j["job_hash"]
        if h in seen_hashes:
            reasons["duplicate_title"] += 1
            continue
        seen_hashes.add(h)

        if j.get("is_gambling"):
            reasons["gambling"] += 1
            continue
        if j.get("is_agency"):
            reasons["agency"] += 1
            continue
        if j.get("work_mode") == "onsite":
            reasons["onsite"] += 1
            continue
        if j.get("requires_german_b2"):
            reasons["german_b2"] += 1
            continue

        filtered.append(j)

    print(f"\n🚫 Hard filters removed {len(jobs) - len(filtered)} jobs:")
    for reason, count in reasons.items():
        if count:
            print(f"   - {reason}: {count}")
    print(f"✅ {len(filtered)} jobs pass hard filters")
    return filtered
