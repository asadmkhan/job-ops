"""
SendGrid email digest — sends a daily summary of new jobs.
Free tier: 100 emails/day — more than enough.
"""

import os
from datetime import datetime


def send_digest(jobs: list[dict], stats: dict):
    """Send daily email digest with top new jobs."""
    api_key = os.environ.get("SENDGRID_KEY", "")
    to_email = os.environ.get("NOTIFY_EMAIL", "")
    from_email = os.environ.get("FROM_EMAIL", to_email)

    if not api_key or not to_email:
        print("  [Email] Skipping — SENDGRID_KEY or NOTIFY_EMAIL not set")
        return

    try:
        import sendgrid
        from sendgrid.helpers.mail import Mail

        top_jobs = [j for j in jobs if j.get("match_score", 0) >= 7.0][:10]
        today = datetime.now().strftime("%A, %d %B %Y")

        # Build HTML email
        job_rows = ""
        tier_colors = {1: "#1d4ed8", 2: "#0891b2", 3: "#7c3aed", 4: "#d97706", 5: "#64748b", 6: "#94a3b8"}
        mode_colors = {"remote": "#16a34a", "hybrid": "#2563eb"}

        for j in top_jobs:
            score = j.get("match_score", 0)
            score_color = "#16a34a" if score >= 8.5 else "#65a30d" if score >= 7 else "#ca8a04"
            tier = j.get("tier", 6)
            tier_color = tier_colors.get(tier, "#94a3b8")
            mode = j.get("work_mode", "")
            mode_color = mode_colors.get(mode, "#64748b")

            job_rows += f"""
            <tr>
              <td style="padding:12px 8px;border-bottom:1px solid #f1f5f9">
                <div style="font-weight:700;color:#0f172a;margin-bottom:3px">{j.get('title','')}</div>
                <div style="color:#64748b;font-size:13px">{j.get('company','')}</div>
                <div style="margin-top:5px;display:flex;gap:6px;flex-wrap:wrap">
                  <span style="font-size:11px;padding:2px 7px;border-radius:3px;background:{tier_color}18;color:{tier_color};border:1px solid {tier_color}30">T{tier} · {j.get('tier_label','')}</span>
                  <span style="font-size:11px;padding:2px 7px;border-radius:3px;background:{mode_color}12;color:{mode_color}">{mode.title()}</span>
                  <span style="font-size:11px;padding:2px 7px;border-radius:3px;color:{score_color};font-weight:700">{score:.1f}/10</span>
                </div>
                {f'<div style="color:#334155;font-size:12px;margin-top:5px;font-style:italic">{j.get("why_apply","")}</div>' if j.get("why_apply") else ""}
              </td>
              <td style="padding:12px 8px;border-bottom:1px solid #f1f5f9;text-align:right;vertical-align:top">
                <a href="{j.get('apply_url','')}" style="display:inline-block;padding:7px 14px;background:#1d4ed8;color:#fff;text-decoration:none;border-radius:5px;font-size:12px;font-weight:700">Apply →</a>
              </td>
            </tr>"""

        dashboard_url = f"https://{os.environ.get('GITHUB_REPOSITORY_OWNER','')}.github.io/{os.environ.get('GITHUB_REPOSITORY','').split('/')[-1] if '/' in os.environ.get('GITHUB_REPOSITORY','') else 'job-search'}/"

        html = f"""
<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body style="font-family:-apple-system,'Segoe UI',sans-serif;background:#f8f9fb;margin:0;padding:20px">
  <div style="max-width:600px;margin:0 auto;background:#fff;border-radius:12px;box-shadow:0 2px 8px rgba(0,0,0,0.06);overflow:hidden">
    <div style="background:#1d4ed8;padding:24px 28px">
      <div style="color:#fff;font-size:20px;font-weight:800">Job Search — Daily Digest</div>
      <div style="color:#bfdbfe;font-size:13px;margin-top:4px">{today}</div>
    </div>
    <div style="padding:20px 28px">
      <div style="display:flex;gap:20px;flex-wrap:wrap;margin-bottom:20px;padding:14px;background:#f8f9fb;border-radius:8px">
        <div style="text-align:center"><div style="font-size:22px;font-weight:800;color:#1d4ed8">{stats.get('new_jobs', len(jobs))}</div><div style="font-size:11px;color:#64748b;text-transform:uppercase;letter-spacing:.05em">New today</div></div>
        <div style="text-align:center"><div style="font-size:22px;font-weight:800;color:#16a34a">{sum(1 for j in jobs if j.get('work_mode')=='remote')}</div><div style="font-size:11px;color:#64748b;text-transform:uppercase;letter-spacing:.05em">Remote</div></div>
        <div style="text-align:center"><div style="font-size:22px;font-weight:800;color:#7c3aed">{sum(1 for j in jobs if j.get('match_score',0)>=8.5)}</div><div style="font-size:11px;color:#64748b;text-transform:uppercase;letter-spacing:.05em">Score ≥8.5</div></div>
        <div style="text-align:center"><div style="font-size:22px;font-weight:800;color:#0891b2">{sum(1 for j in jobs if j.get('tier',6)==1)}</div><div style="font-size:11px;color:#64748b;text-transform:uppercase;letter-spacing:.05em">Bavaria</div></div>
      </div>
      <h2 style="font-size:15px;font-weight:700;color:#0f172a;margin:0 0 12px">Top {len(top_jobs)} matches today</h2>
      <table width="100%" cellpadding="0" cellspacing="0">
        {job_rows}
      </table>
      <div style="margin-top:20px;text-align:center">
        <a href="{dashboard_url}" style="display:inline-block;padding:12px 24px;background:#0f172a;color:#fff;text-decoration:none;border-radius:8px;font-weight:700;font-size:14px">View full dashboard →</a>
      </div>
    </div>
    <div style="padding:16px 28px;background:#f8f9fb;border-top:1px solid #e2e8f0;font-size:11px;color:#94a3b8;text-align:center">
      Job Search Automation · Running on GitHub Actions · {today}
    </div>
  </div>
</body>
</html>"""

        message = Mail(
            from_email=from_email,
            to_emails=to_email,
            subject=f"🎯 {stats.get('new_jobs', len(jobs))} new jobs today — {today}",
            html_content=html
        )

        sg = sendgrid.SendGridAPIClient(api_key=api_key)
        response = sg.send(message)
        print(f"  [Email] Sent — status {response.status_code}")

    except Exception as e:
        print(f"  [Email] Failed: {e}")
