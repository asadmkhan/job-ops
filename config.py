"""
Central configuration for the job search system.
Edit this file to update job titles, target companies, filters, etc.
"""

# ── JOB TITLES ─────────────────────────────────────────────────────────────
JOB_TITLES_EN = [
    "Senior .NET Developer",
    "Senior .NET Engineer",
    "C# Full Stack Developer",
    "Senior Full Stack Developer .NET",
    "Technical Lead .NET",
    "Tech Lead Full Stack",
    "Senior Software Engineer .NET",
    "AI Platform Engineer",
    "Senior AI Engineer",
    "LLM Engineer",
    "Applied AI Engineer",
    "Senior Angular Developer",
    "Senior React Developer",
    "Principal Software Engineer",
    "Staff Software Engineer",
    "Engineering Lead .NET",
    "Solutions Architect .NET",
    "Full Stack .NET Angular",
]

JOB_TITLES_DE = [
    "Senior .NET Entwickler",
    "Full Stack Entwickler C#",
    "Technical Lead .NET",
    "Softwarearchitekt C#",
    "Senior Angular Entwickler",
    "KI Entwickler .NET",
    "Leitender Softwareentwickler .NET",
]

# ── LOCATION CONFIG ─────────────────────────────────────────────────────────
CANDIDATE_LOCATION = "Ingolstadt, Bavaria, Germany"
CANDIDATE_LAT = 48.7665
CANDIDATE_LON = 11.4258

LOCATION_TIERS = {
    1: {"name": "Bavaria", "cities": ["Munich", "Ingolstadt", "Nuremberg", "Augsburg", "Regensburg", "Erlangen", "Landshut"], "country": "de"},
    2: {"name": "Germany", "cities": ["Berlin", "Frankfurt", "Hamburg", "Stuttgart", "Cologne", "Düsseldorf", "Leipzig", "Dresden"], "country": "de"},
    3: {"name": "DACH", "cities": ["Vienna", "Zurich", "Basel", "Bern", "Graz"], "country": ["at", "ch"]},
    4: {"name": "EU", "cities": ["Amsterdam", "Dublin", "Paris", "Warsaw", "Prague", "Stockholm"], "country": ["nl", "ie", "fr", "pl", "cz", "se"]},
    5: {"name": "Europe", "cities": ["London", "Oslo", "Copenhagen"], "country": ["gb", "no", "dk"]},
    6: {"name": "Worldwide Remote", "cities": [], "country": "remote"},
}

# ── SALARY FILTERS ──────────────────────────────────────────────────────────
MIN_SALARY_EUR = 80000
MIN_FREELANCE_DAY_RATE = 450

# ── LANGUAGE FILTERS ────────────────────────────────────────────────────────
# Keywords that indicate English is acceptable (include job)
ENGLISH_OK_KEYWORDS = [
    "english", "englisch ausreichend", "english working language",
    "arbeitssprache englisch", "internationale teams", "international team",
    "english sufficient", "no german required", "english is enough",
]
# Keywords that disqualify (require German B2+)
GERMAN_REQUIRED_KEYWORDS = [
    "fließende deutschkenntnisse", "verhandlungssicheres deutsch",
    "c1 deutsch", "c2 deutsch", "muttersprachliche deutschkenntnisse",
    "deutsch auf muttersprachlichem niveau",
]

# ── GAMBLING COMPANIES (hard block) ────────────────────────────────────────
GAMBLING_COMPANIES = [
    "bet365", "flutter entertainment", "kindred group", "gvc holdings",
    "entain", "pokerstars", "888 holdings", "leovegas", "tipico",
    "betsson", "bwin", "unibet", "draftkings", "fanduel", "william hill",
    "ladbrokes", "paddy power", "betfair", "lottoland", "lotto24",
    "betway", "mrgreen", "casumo", "betvictor", "coral",
]

# ── AGENCY DETECTION KEYWORDS ───────────────────────────────────────────────
AGENCY_KEYWORDS = [
    "on behalf of our client",
    "our client is looking for",
    "we are a recruitment",
    "we are a staffing",
    "talent acquisition firm",
    "confidential employer",
    "register your interest with us",
    "submit your cv to our team",
    "our client, a leading",
    "recruiting on behalf",
    "staffing agency",
    "headhunter",
    "our client requires",
    "working with a leading",
    "we are working with",
    "we have partnered with",
    "exclusive partnership",
    "retained search",
    "executive search firm",
    "talent solutions",
    "a global recruitment",
    "a leading recruitment",
    "specialist recruitment",
    "our client organisation",
]

# Known recruiting agency company names (company field matching)
AGENCY_COMPANY_NAMES = [
    "noir", "hays", "michael page", "robert half", "adecco", "randstad",
    "manpower", "harvey nash", "modis", "experis", "kelly services",
    "reed", "talenthaus", "iventa", "nttdata", "cpl", "akkodis",
    "aston carter", "allegis", "teksystems", "apex group", "sii",
    "devskiller", "softchoice", "hexaware", "infosys bpm", "wipro",
    "cognizant", "capgemini", "dxc technology", "leidos", "saic",
    "momentum", "igate", "comsys", "spherion", "staffmark",
    "insight global", "cybercoders", "execu-search", "genesis10",
    "la mondiale", "nigel frank", "jefferson frank", "mason frank",
    "oscar technology", "talentio", "antal", "corestaff",
    "glocomms", "phaidon", "selby jennings", "marks sattin",
    "barclay simpson", "oakleaf partnership", "astbury marsden",
    "chs consulting", "eames consulting", "freshminds",
]

AGENCY_DOMAINS = [
    "hays.de", "hays.com", "michaelpage.de", "robertwalters.com",
    "adecco.de", "randstad.de", "manpower.de", "harvey-nash.de",
    "modis.com", "experis.com", "header.hr", "talenthaus.de",
    "iventa.at", "nttdata.com", "roberthhalf.de", "roberthalf.com",
    "noir.io", "noirgroup.com", "nigelfrank.com", "jeffersonfrank.com",
    "masonfrank.com", "oscartech.com", "antal.com", "glocomms.com",
    "phaidon.com", "selbyjennings.com", "markssattin.co.uk",
    "corecruitment.com", "cpl.com", "akkodis.com", "sii.pl",
    "cybercoders.com", "insightglobal.com", "teksystems.com",
]

# ── WORK MODE DETECTION ─────────────────────────────────────────────────────
REMOTE_KEYWORDS = ["remote", "work from home", "wfh", "fully remote", "100% remote", "homeoffice"]
HYBRID_KEYWORDS = ["hybrid", "teilweise remote", "mix of remote"]
ONSITE_KEYWORDS = ["on-site only", "onsite only", "vor ort", "office based", "in-office"]

# ── TECH STACK KEYWORDS (for matching) ─────────────────────────────────────
CORE_STACK = [".net", "c#", "asp.net", "angular", "react", "typescript",
              "azure", "docker", "kubernetes", "microservices", "entity framework"]
AI_STACK = ["rag", "llm", "langchain", "vector database", "azure openai",
            "semantic kernel", "agentic", "mcp", "model context protocol",
            "embeddings", "ai platform", "generative ai"]
SAP_STACK = ["sap", "sap business one", "sap s/4hana", "sap hana", "sap service layer"]

# ── TARGET COMPANIES — ATS DIRECT LOOP ─────────────────────────────────────
# Format: {"slug": "greenhouse-or-lever-slug", "ats": "greenhouse|lever", "name": "Company Name", "tier": 1}
ATS_COMPANIES = [
    # Bavaria / Munich
    {"slug": "jetbrains", "ats": "greenhouse", "name": "JetBrains", "tier": 1},
    {"slug": "celonis", "ats": "greenhouse", "name": "Celonis", "tier": 1},
    {"slug": "personio", "ats": "greenhouse", "name": "Personio", "tier": 1},
    {"slug": "stylight", "ats": "greenhouse", "name": "Stylight", "tier": 1},
    {"slug": "check24", "ats": "greenhouse", "name": "CHECK24", "tier": 1},
    {"slug": "westwing", "ats": "greenhouse", "name": "Westwing", "tier": 1},
    {"slug": "allianz-technology", "ats": "greenhouse", "name": "Allianz Technology", "tier": 1},
    {"slug": "liqtech", "ats": "lever", "name": "LiqTech", "tier": 1},
    {"slug": "gieseckedevrient", "ats": "greenhouse", "name": "Giesecke+Devrient", "tier": 1},
    # Germany
    {"slug": "zalando", "ats": "greenhouse", "name": "Zalando", "tier": 2},
    {"slug": "n26", "ats": "greenhouse", "name": "N26", "tier": 2},
    {"slug": "traderepublic", "ats": "lever", "name": "Trade Republic", "tier": 2},
    {"slug": "deliveryhero", "ats": "greenhouse", "name": "Delivery Hero", "tier": 2},
    {"slug": "contentful", "ats": "greenhouse", "name": "Contentful", "tier": 2},
    {"slug": "getyourguide", "ats": "greenhouse", "name": "GetYourGuide", "tier": 2},
    {"slug": "hellofresh", "ats": "greenhouse", "name": "HelloFresh", "tier": 2},
    {"slug": "sumup", "ats": "greenhouse", "name": "SumUp", "tier": 2},
    {"slug": "idealo", "ats": "greenhouse", "name": "Idealo", "tier": 2},
    {"slug": "thermondo", "ats": "lever", "name": "Thermondo", "tier": 2},
    {"slug": "moonfare", "ats": "greenhouse", "name": "Moonfare", "tier": 2},
    {"slug": "auxmoney", "ats": "greenhouse", "name": "auxmoney", "tier": 2},
    {"slug": "biontech", "ats": "greenhouse", "name": "BioNTech", "tier": 2},
    {"slug": "enpal", "ats": "greenhouse", "name": "Enpal", "tier": 2},
    # EU / International with Germany presence
    {"slug": "diligentcorporation", "ats": "greenhouse", "name": "Diligent", "tier": 1},
    {"slug": "mitratech", "ats": "greenhouse", "name": "Mitratech", "tier": 4},
    {"slug": "anaplan", "ats": "greenhouse", "name": "Anaplan", "tier": 4},
    {"slug": "allbooked", "ats": "greenhouse", "name": "Skedda/AllBooked", "tier": 4},
    {"slug": "world4822stri986des", "ats": "greenhouse", "name": "WorldStrides", "tier": 4},
    {"slug": "grammarly", "ats": "greenhouse", "name": "Grammarly/Superhuman", "tier": 2},
    {"slug": "miro-eng", "ats": "greenhouse", "name": "Miro", "tier": 4},
    {"slug": "adyen", "ats": "greenhouse", "name": "Adyen", "tier": 4},
    {"slug": "criteo", "ats": "greenhouse", "name": "Criteo", "tier": 4},
    {"slug": "booking", "ats": "greenhouse", "name": "Booking.com", "tier": 4},
    {"slug": "elastic", "ats": "greenhouse", "name": "Elastic", "tier": 4},
    {"slug": "netlify", "ats": "greenhouse", "name": "Netlify", "tier": 6},
    {"slug": "postman", "ats": "greenhouse", "name": "Postman", "tier": 6},
    {"slug": "grafana", "ats": "greenhouse", "name": "Grafana Labs", "tier": 6},
    {"slug": "sentry", "ats": "greenhouse", "name": "Sentry", "tier": 6},
    {"slug": "hashicorp", "ats": "greenhouse", "name": "HashiCorp", "tier": 6},
    # myneva via Personio (direct URL pattern)
    {"slug": "myneva-group", "ats": "personio", "name": "myneva Group", "tier": 1},
    # Lever companies
    {"slug": "eleks", "ats": "lever", "name": "ELEKS", "tier": 4},
    {"slug": "great-gray-group", "ats": "lever", "name": "Great Gray", "tier": 6},
    {"slug": "connecteam", "ats": "greenhouse", "name": "Connecteam", "tier": 4},
    {"slug": "form3tech", "ats": "greenhouse", "name": "Form3", "tier": 5},
    {"slug": "monzo", "ats": "greenhouse", "name": "Monzo", "tier": 5},
    {"slug": "wise", "ats": "greenhouse", "name": "Wise", "tier": 5},
    {"slug": "checkout-com", "ats": "greenhouse", "name": "Checkout.com", "tier": 5},
    {"slug": "revolut", "ats": "lever", "name": "Revolut", "tier": 5},
    {"slug": "deepl", "ats": "greenhouse", "name": "DeepL", "tier": 2},
    {"slug": "rewe-digital", "ats": "greenhouse", "name": "REWE Digital", "tier": 2},
    {"slug": "flixbus", "ats": "greenhouse", "name": "FlixBus", "tier": 1},
    {"slug": "preply", "ats": "greenhouse", "name": "Preply", "tier": 4},
    {"slug": "tier-mobility", "ats": "greenhouse", "name": "TIER Mobility", "tier": 2},
    {"slug": "dance", "ats": "lever", "name": "Dance", "tier": 2},
    {"slug": "infarm", "ats": "greenhouse", "name": "Infarm", "tier": 2},
    {"slug": "billie", "ats": "greenhouse", "name": "Billie", "tier": 2},
    {"slug": "clark", "ats": "greenhouse", "name": "Clark", "tier": 2},
    {"slug": "wefox", "ats": "greenhouse", "name": "wefox", "tier": 2},
    {"slug": "moss", "ats": "greenhouse", "name": "Moss", "tier": 2},
    {"slug": "solarisbank", "ats": "greenhouse", "name": "Solaris", "tier": 2},
    {"slug": "compeon", "ats": "greenhouse", "name": "Compeon", "tier": 2},
    {"slug": "taxfix", "ats": "greenhouse", "name": "Taxfix", "tier": 2},
    {"slug": "tourlane", "ats": "greenhouse", "name": "Tourlane", "tier": 2},
    {"slug": "coachhub", "ats": "greenhouse", "name": "CoachHub", "tier": 2},
    {"slug": "babbel", "ats": "greenhouse", "name": "Babbel", "tier": 2},
    {"slug": "sofatutor", "ats": "greenhouse", "name": "sofatutor", "tier": 2},
    {"slug": "quantco", "ats": "greenhouse", "name": "QuantCo", "tier": 2},
    {"slug": "isar-aerospace", "ats": "greenhouse", "name": "Isar Aerospace", "tier": 1},
    {"slug": "flix", "ats": "greenhouse", "name": "Flix", "tier": 1},
    {"slug": "aleph-alpha", "ats": "greenhouse", "name": "Aleph Alpha", "tier": 2},
    {"slug": "darkstore", "ats": "greenhouse", "name": "Getir", "tier": 2},
    {"slug": "bitpanda", "ats": "greenhouse", "name": "Bitpanda", "tier": 3},
    {"slug": "dynatrace", "ats": "greenhouse", "name": "Dynatrace", "tier": 3},
    {"slug": "tricentis", "ats": "greenhouse", "name": "Tricentis", "tier": 3},
    {"slug": "storebox", "ats": "greenhouse", "name": "Storebox", "tier": 3},
    {"slug": "jedox", "ats": "personio", "name": "Jedox GmbH", "tier": 2},
]

# ── SCORING PROMPT TEMPLATE ─────────────────────────────────────────────────
CANDIDATE_PROFILE = """
CANDIDATE: Asad Mateen Khan — Senior Software Engineer (.NET Full Stack) & Technical Lead, AI Platform Engineering
Location: Ingolstadt, Bavaria, Germany | EU citizen | English C2, German B1
Experience: 13+ years

Core Stack: C#, .NET 5-10, ASP.NET Core, Web API, REST, Microservices, GraphQL, gRPC, Entity Framework Core,
Angular (7-19), React, Next.js, TypeScript, RxJS, NgRx, Azure, Docker, Kubernetes, CI/CD, Redis,
Elasticsearch, RabbitMQ, Kafka, SQL Server, PostgreSQL, MongoDB

AI/Modern: RAG (production - built real system over SAP metadata), MCP client/server (Node.js + Python),
LLM Orchestration, Agentic Workflows, LangChain, Vector DBs (Pinecone, pgvector), Azure OpenAI,
Semantic Kernel, FastAPI

Architecture: Clean Architecture, DDD, CQRS, Event-Driven, Technical Lead of 8-person teams

Domain Experience: SAP Business One (SAP Service Layer, SAP HANA), ERP/CRM systems, multi-tenant SaaS
"""

SCORING_PROMPT = """You are a job matching expert. Score this job listing for the candidate below.

CANDIDATE PROFILE:
{candidate_profile}

JOB LISTING:
Title: {title}
Company: {company}
Location: {location}
Work Mode: {work_mode}
Employment: {employment}
Salary: {salary}
Description: {description}

Score this job 0.0 to 10.0 using these criteria:
+3.0 Core stack match (.NET/C# + Angular or React present in JD)
+2.0 Seniority match (Senior/Lead/Principal/Staff level)
+2.0 AI/LLM relevance (RAG, LLM, MCP, Azure OpenAI, embeddings explicitly mentioned)
+1.0 Architecture match (Microservices, DDD, CQRS, Clean Architecture)
+1.0 SAP/ERP domain bonus (candidate has direct SAP Business One production experience)
+1.0 Azure + Kubernetes in requirements
-1.0 Stack mismatch (Java/Python primary, no .NET anywhere)
-1.0 German language requirement unclear or too high

Also check:
- Is this a gambling/iGaming company? (yes/no)
- Is this from a staffing/recruitment agency? (yes/no)  
- Does it require German beyond B1? (yes/no)
- Is it remote or hybrid? (remote/hybrid/onsite)

Write a 1-sentence WHY APPLY if score >= 7.0 (referencing the candidate's specific experience).
Write a 1-sentence WATCH OUT if there are concerns.

Respond in this exact JSON format:
{{
  "score": 8.5,
  "is_gambling": false,
  "is_agency": false,
  "requires_german_b2plus": false,
  "work_mode_confirmed": "hybrid",
  "why_apply": "Your production RAG system and SAP experience directly match what this role needs.",
  "watch_out": "50% onsite in Munich — confirm exact days before applying."
}}"""
