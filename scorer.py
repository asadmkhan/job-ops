"""
OpenAI scoring layer.
Scores jobs using GPT-4o-mini (fast + cheap) — ~€0.05 per 300-job run.
Writes WHY APPLY / WATCH OUT, confirms work mode.
"""

import os
import json
import time
from openai import OpenAI
from config import SCORING_PROMPT, CANDIDATE_PROFILE


def score_jobs(jobs: list[dict], batch_size: int = 20) -> list[dict]:
    """
    Score all jobs using GPT-4o-mini.
    Jobs scoring >= 5.0 kept, rest dropped.
    Returns scored and filtered list.
    """
    if not jobs:
        return []

    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    scored = []
    total = len(jobs)
    print(f"\n🤖 Scoring {total} jobs with GPT-4o-mini...")

    for i, job in enumerate(jobs):
        if i % 10 == 0:
            print(f"   Scoring {i+1}/{total}...")

        try:
            prompt = SCORING_PROMPT.format(
                candidate_profile=CANDIDATE_PROFILE,
                title=job.get("title", ""),
                company=job.get("company", ""),
                location=job.get("location", ""),
                work_mode=job.get("work_mode", "unknown"),
                employment=job.get("employment_type", ""),
                salary=job.get("salary_text", "not stated"),
                description=job.get("description", "")[:1500] or "[No description available]",
            )

            response = client.chat.completions.create(
                model="gpt-4o-mini",
                max_tokens=400,
                temperature=0,
                response_format={"type": "json_object"},
                messages=[
                    {
                        "role": "system",
                        "content": "You are a job matching expert. Always respond with valid JSON only."
                    },
                    {"role": "user", "content": prompt}
                ]
            )

            raw = response.choices[0].message.content.strip()

            # Extract JSON even if wrapped in markdown
            if "```" in raw:
                raw = raw.split("```")[1].replace("json", "").strip()

            result = json.loads(raw)
            score = float(result.get("score", 0))

            # Drop low-scoring jobs
            if score < 5.0:
                continue

            # Update job with scoring results
            job["match_score"] = score
            job["why_apply"] = result.get("why_apply", "")
            job["watch_out"] = result.get("watch_out", "")

            # Override work mode if AI identified it more precisely
            if result.get("work_mode_confirmed") in ["remote", "hybrid", "onsite"]:
                job["work_mode"] = result["work_mode_confirmed"]

            # Re-check gambling/agency from AI analysis
            if result.get("is_gambling"):
                job["is_gambling"] = True
                continue
            if result.get("is_agency"):
                job["is_agency"] = True
                continue

            # Drop if German B2+ required
            if result.get("requires_german_b2plus"):
                job["requires_german_b2"] = True
                continue

            scored.append(job)
            time.sleep(0.05)  # light rate limiting

        except json.JSONDecodeError:
            job["match_score"] = 5.0
            job["why_apply"] = "Review manually — scoring unavailable."
            scored.append(job)
        except Exception as e:
            print(f"   ⚠ Scoring error for '{job.get('title', '')}': {e}")
            job["match_score"] = 5.0
            scored.append(job)

    # Sort by score descending, then by tier ascending (Bavaria first)
    scored.sort(key=lambda j: (-j["match_score"], j["tier"]))

    print(f"✅ Scoring complete: {len(scored)} jobs with score ≥ 5.0")
    print(f"   Top 5 scores: {[round(j['match_score'],1) for j in scored[:5]]}")
    return scored
