# JobOps — Automated Job Search

**Automated daily job search across 250+ sites. Runs free on GitHub. Results in Supabase. Interactive dashboard published via GitHub Pages.**

---

## What this does

Every morning at 7am CET (automatically):
1. Fetches jobs from 5 source layers (JSearch, Adzuna, Bundesagentur, 80+ ATS companies, remoteok)
2. Deduplicates against Supabase — only NEW listings continue
3. Filters out gambling companies, agencies, onsite-only, B2+ German
4. Scores remaining jobs with Claude Haiku against your resume profile
5. Regenerates your interactive HTML dashboard (published via GitHub Pages)
6. Sends you an email digest with today's top matches

You can also run it manually: `python main.py`

---

## Step 1 — Fork / clone this repo

```bash
git clone https://github.com/yourusername/job-search-automation
cd job-search-automation
```

---

## Step 2 — Set up Supabase database (free, 5 minutes)

1. Go to [supabase.com](https://supabase.com) → New Project
2. Open **SQL Editor** → paste the contents of `database.py` → find the `SCHEMA_SQL` variable at the bottom → copy and run it
3. Go to **Project Settings → API**:
   - Copy **Project URL** → this is `SUPABASE_URL`
   - Copy **service_role key** (NOT anon key) → this is `SUPABASE_KEY`

---

## Step 3 — Get your API keys

| Service | Cost | Where to get |
|---------|------|--------------|
| Supabase | Free | Settings → API |
| JSearch (RapidAPI) | $10/month | [rapidapi.com](https://rapidapi.com) → search "JSearch" → subscribe Basic |
| Adzuna | Free | [developer.adzuna.com](https://developer.adzuna.com) → register |
| Anthropic (Claude) | ~€2/month | [console.anthropic.com](https://console.anthropic.com) → API keys |
| Apify | $5/month | [apify.com](https://apify.com) → Settings → Integrations |
| SendGrid | Free | [sendgrid.com](https://sendgrid.com) → Settings → API Keys |

---

## Step 4 — Set up for local development

```bash
# Install dependencies
pip install -r requirements.txt

# Copy env template
cp .env.example .env

# Edit .env and fill in your keys
nano .env   # or code .env, or notepad .env on Windows

# Run it!
python main.py
```

Your dashboard will appear at `docs/index.html` — double-click to open.

---

## Step 5 — Set up GitHub for daily automation

### 5a. Create GitHub repo and push code
```bash
git init
git add .
git commit -m "Initial setup"
git remote add origin https://github.com/yourusername/job-search-automation
git push -u origin main
```

### 5b. Add secrets (Settings → Secrets and variables → Actions → New repository secret)

Add each of these:
- `SUPABASE_URL`
- `SUPABASE_KEY`
- `RAPIDAPI_KEY`
- `ADZUNA_APP_ID`
- `ADZUNA_APP_KEY`
- `ANTHROPIC_API_KEY`
- `APIFY_TOKEN`
- `SENDGRID_KEY`
- `NOTIFY_EMAIL` (your email address)
- `FROM_EMAIL` (the "from" address for emails)

### 5c. Enable GitHub Pages
1. Settings → Pages
2. Source: **Deploy from a branch**
3. Branch: **main** / **docs** folder
4. Save

Your dashboard will be live at: `https://yourusername.github.io/job-search-automation/`

### 5d. Trigger a manual run (to test)
- Actions tab → Daily Job Search → Run workflow

---

## Usage

### Run locally (full pipeline)
```bash
python main.py
```

### Run locally without email
```bash
python main.py --no-email
```

### Run locally without Claude scoring (faster, cheaper — good for testing)
```bash
python main.py --no-score
```

### Just regenerate dashboard from existing DB data
```bash
python main.py --dashboard-only
```

---

## Customize

### Add more job titles
Edit `config.py` → `JOB_TITLES_EN` and `JOB_TITLES_DE`

### Add more target companies (ATS direct loop)
Edit `config.py` → `ATS_COMPANIES` list. Find the company slug:
- Greenhouse: `boards.greenhouse.io/[SLUG]/jobs.json`
- Lever: `api.lever.co/v0/postings/[SLUG]`

### Change salary minimum
Edit `config.py` → `MIN_SALARY_EUR`

### Change location priority
Edit `config.py` → `LOCATION_TIERS`

---

## Cost breakdown

| Service | Monthly cost |
|---------|-------------|
| JSearch (RapidAPI Basic) | $10 |
| Apify | $5 |
| Claude Haiku API | ~€2 |
| Adzuna | FREE |
| Bundesagentur API | FREE |
| ATS direct loop | FREE |
| GitHub Actions | FREE |
| GitHub Pages | FREE |
| Supabase | FREE |
| SendGrid | FREE |
| **Total** | **~€17/month** |

---

## Troubleshooting

**"No module named supabase"** → `pip install -r requirements.txt`

**"SUPABASE_URL not set"** → copy `.env.example` to `.env` and fill in values

**GitHub Actions failing** → check Secrets are added correctly in Settings → Secrets

**Dashboard not updating on GitHub Pages** → check Actions → latest run for errors

**No jobs appearing** → run `python main.py --no-score` first to test data flow without API costs
