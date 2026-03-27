"""
Main entry point — runs the complete job search pipeline.
Usage:
  python main.py              # full run (fetch + score + save + email + dashboard)
  python main.py --no-email   # skip email
  python main.py --no-score   # skip Claude scoring (faster, cheaper)
  python main.py --dashboard-only  # just regenerate dashboard from DB
"""

import os
import sys
import time
import argparse
from datetime import datetime, timezone
from dotenv import load_dotenv

# Load .env file if running locally
load_dotenv()

from scraper import fetch_all_jobs, apply_hard_filters
from scorer import score_jobs
from database import get_client, upsert_jobs, get_jobs_for_dashboard, log_run
from emailer import send_digest
from dashboard_gen import generate_dashboard


def main():
    parser = argparse.ArgumentParser(description="Job Search Automation")
    parser.add_argument("--no-email", action="store_true", help="Skip email digest")
    parser.add_argument("--no-score", action="store_true", help="Skip Claude scoring")
    parser.add_argument("--dashboard-only", action="store_true", help="Only regenerate dashboard")
    args = parser.parse_args()

    start_time = time.time()
    print(f"\n{'='*60}")
    print(f"JobOps Pipeline — {datetime.now().strftime('%Y-%m-%d %H:%M CET')}")
    print(f"{'='*60}")

    # Connect to Supabase
    print("\n📡 Connecting to Supabase...")
    try:
        db = get_client()
        print("  ✓ Connected")
    except Exception as e:
        print(f"  ✗ Supabase connection failed: {e}")
        print("  Check SUPABASE_URL and SUPABASE_KEY environment variables")
        sys.exit(1)

    # Dashboard-only mode
    if args.dashboard_only:
        print("\n📊 Regenerating dashboard from database...")
        jobs = get_jobs_for_dashboard(db)
        generate_dashboard(jobs, "docs/index.html")
        print(f"\n✅ Done in {time.time()-start_time:.1f}s")
        return

    stats = {"sources_used": [], "success": True}

    # ── STEP 1: FETCH FROM ALL SOURCES ─────────────────────────────────────
    raw_jobs, source_stats = fetch_all_jobs()
    stats["total_fetched"] = len(raw_jobs)
    stats["sources_used"] = list(source_stats.keys())

    # ── STEP 2: HARD FILTERS ────────────────────────────────────────────────
    filtered_jobs = apply_hard_filters(raw_jobs)
    stats["after_filter"] = len(filtered_jobs)

    # ── STEP 3: DEDUPLICATION (check against Supabase) ──────────────────────
    print(f"\n🗄  Saving {len(filtered_jobs)} jobs to Supabase (dedup check)...")
    new_count, skipped, new_jobs = upsert_jobs(db, filtered_jobs)
    stats["new_jobs"] = new_count
    print(f"  ✓ {new_count} new jobs inserted, {skipped} already known — skipped")

    # ── STEP 4: SCORE NEW JOBS WITH CLAUDE ──────────────────────────────────
    if not args.no_score and new_count > 0:
        # new_jobs already identified before insertion — use directly
        if new_jobs:
            scored = score_jobs(new_jobs)
            stats["after_scoring"] = len(scored)

            # Update scores in Supabase
            print(f"\n💾 Updating scores in Supabase...")
            for job in scored:
                db.table("jobs").update({
                    "match_score": job["match_score"],
                    "why_apply": job.get("why_apply", ""),
                    "watch_out": job.get("watch_out", ""),
                    "work_mode": job.get("work_mode", ""),
                    "is_gambling": job.get("is_gambling", False),
                    "is_agency": job.get("is_agency", False),
                    "requires_german_b2": job.get("requires_german_b2", False),
                }).eq("job_hash", job["job_hash"]).execute()
            print(f"  ✓ {len(scored)} jobs scored and updated")
    else:
        stats["after_scoring"] = new_count
        if args.no_score:
            print("\n⏭  Scoring skipped (--no-score flag)")

    # ── STEP 5: GENERATE DASHBOARD ──────────────────────────────────────────
    print("\n📊 Generating dashboard...")
    all_jobs = get_jobs_for_dashboard(db)
    dashboard_path = generate_dashboard(all_jobs, "docs/index.html")

    # ── STEP 6: SEND EMAIL ──────────────────────────────────────────────────
    if not args.no_email:
        print("\n📧 Sending email digest...")
        # Only email today's new jobs
        new_for_email = [j for j in all_jobs if j.get("match_score", 0) >= 6.0][:50]
        send_digest(new_for_email, stats)
    else:
        print("\n⏭  Email skipped (--no-email flag)")

    # ── STEP 7: LOG RUN ─────────────────────────────────────────────────────
    stats["duration_seconds"] = int(time.time() - start_time)
    log_run(db, stats)

    # ── SUMMARY ─────────────────────────────────────────────────────────────
    duration = time.time() - start_time
    print(f"\n{'='*60}")
    print(f"✅ Pipeline complete in {duration:.1f}s")
    print(f"   Fetched:      {stats.get('total_fetched', 0):,} raw jobs")
    print(f"   After filter: {stats.get('after_filter', 0):,} jobs")
    print(f"   New today:    {stats.get('new_jobs', 0):,} jobs (not seen before)")
    print(f"   After score:  {stats.get('after_scoring', 0):,} jobs scored ≥5.0")
    print(f"   Dashboard:    {dashboard_path}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
