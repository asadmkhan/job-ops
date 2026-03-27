"""
Supabase database interface.
All DB operations go through this module.
Works identically from GitHub Actions and local machine — same cloud DB.
"""

import os
import json
import hashlib
from datetime import datetime, timezone
from supabase import create_client, Client


def get_client() -> Client:
    url = os.environ["SUPABASE_URL"]
    key = os.environ["SUPABASE_KEY"]
    return create_client(url, key)


def make_job_hash(title: str, company: str, url: str) -> str:
    """Create a unique hash for deduplication."""
    raw = f"{title.lower().strip()}{company.lower().strip()}{url.strip()}"
    return hashlib.sha256(raw.encode()).hexdigest()[:32]


def get_seen_hashes(client: Client) -> set:
    """Return all job hashes seen in last 30 days."""
    result = client.table("jobs").select("job_hash").execute()
    return {row["job_hash"] for row in result.data}


def upsert_jobs(client: Client, jobs: list[dict]) -> tuple[int, int, list]:
    """
    Insert new jobs, skip duplicates.
    Returns (inserted, skipped, new_jobs_list).
    """
    if not jobs:
        return 0, 0, []

    seen = get_seen_hashes(client)
    new_jobs = [j for j in jobs if j["job_hash"] not in seen]
    skipped = len(jobs) - len(new_jobs)

    if new_jobs:
        # Insert in batches of 50
        for i in range(0, len(new_jobs), 50):
            batch = new_jobs[i : i + 50]
            # Clean empty strings from timestamp fields — PostgreSQL rejects ""
            timestamp_fields = ["posted_date", "fetched_date", "status_updated_at"]
            for job in batch:
                for field in timestamp_fields:
                    if field in job and (job[field] == "" or job[field] is None):
                        job[field] = None
                # Also clean any other None-able fields that might be empty strings
                for key, val in job.items():
                    if val == "":
                        job[key] = None
            client.table("jobs").insert(batch).execute()

    return len(new_jobs), skipped, new_jobs


def get_jobs_for_dashboard(client: Client, days: int = 7) -> list[dict]:
    """Get all jobs from the last N days, ordered by score desc."""
    result = (
        client.table("jobs")
        .select("*")
        .order("match_score", desc=True)
        .limit(2000)
        .execute()
    )
    return result.data


def log_run(client: Client, stats: dict):
    """Log a scrape run to the runs table."""
    client.table("scrape_runs").insert(
        {
            "run_date": datetime.now(timezone.utc).isoformat(),
            "total_fetched": stats.get("total_fetched", 0),
            "new_jobs": stats.get("new_jobs", 0),
            "after_filter": stats.get("after_filter", 0),
            "after_scoring": stats.get("after_scoring", 0),
            "sources_used": stats.get("sources_used", []),
            "duration_seconds": stats.get("duration_seconds", 0),
            "success": stats.get("success", True),
        }
    ).execute()


# ── Supabase SQL schema (run this once in Supabase SQL editor) ──────────────
SCHEMA_SQL = """
-- Run this once in your Supabase SQL editor to set up the database.

CREATE TABLE IF NOT EXISTS jobs (
    id                   UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    job_hash             TEXT UNIQUE NOT NULL,
    title                TEXT NOT NULL,
    company              TEXT NOT NULL,
    company_full         TEXT,
    location             TEXT,
    country              TEXT,
    work_mode            TEXT,
    employment_type      TEXT DEFAULT 'permanent',
    company_size         TEXT,
    salary_text          TEXT,
    salary_min           INTEGER,
    salary_max           INTEGER,
    match_score          FLOAT DEFAULT 0,
    why_apply            TEXT,
    watch_out            TEXT,
    apply_url            TEXT,
    ats_type             TEXT,
    source               TEXT,
    tier                 INTEGER DEFAULT 6,
    tier_label           TEXT,
    stack                TEXT[],
    language_requirement TEXT,
    ai_bonus             BOOLEAN DEFAULT FALSE,
    sap_bonus            BOOLEAN DEFAULT FALSE,
    commutable           BOOLEAN DEFAULT FALSE,
    flags                TEXT[],
    is_gambling          BOOLEAN DEFAULT FALSE,
    is_agency            BOOLEAN DEFAULT FALSE,
    requires_german_b2   BOOLEAN DEFAULT FALSE,
    posted_date          TIMESTAMPTZ,
    fetched_date         TIMESTAMPTZ DEFAULT NOW(),
    status               TEXT DEFAULT 'new',
    status_updated_at    TIMESTAMPTZ,
    status_notes         TEXT
);

CREATE INDEX IF NOT EXISTS idx_jobs_score ON jobs(match_score DESC);
CREATE INDEX IF NOT EXISTS idx_jobs_tier ON jobs(tier, match_score DESC);
CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);
CREATE INDEX IF NOT EXISTS idx_jobs_fetched ON jobs(fetched_date DESC);

CREATE TABLE IF NOT EXISTS scrape_runs (
    id               UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    run_date         TIMESTAMPTZ DEFAULT NOW(),
    total_fetched    INTEGER,
    new_jobs         INTEGER,
    after_filter     INTEGER,
    after_scoring    INTEGER,
    sources_used     TEXT[],
    duration_seconds INTEGER,
    success          BOOLEAN DEFAULT TRUE
);

-- Enable row-level security (optional but recommended)
ALTER TABLE jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE scrape_runs ENABLE ROW LEVEL SECURITY;

-- Allow all operations with the service role key
CREATE POLICY "Service role full access" ON jobs FOR ALL USING (true);
CREATE POLICY "Service role full access" ON scrape_runs FOR ALL USING (true);
"""
