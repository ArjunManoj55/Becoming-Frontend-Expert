# Job Finder MCP

A beginner-friendly Python **MCP (Model Context Protocol)** server that:
1. Reads a candidate's **resume PDF** using PyMuPDF.
2. Uses an **OpenAI LLM** to understand the resume and generate structured job search filters.
3. **Searches**, **filters**, and retrieves **details** for matching jobs.

## How MCP works (in 4 steps)

1. `main.py` creates a `FastMCP` server and registers Python functions as **tools**.
2. An MCP client (VS Code, Cursor, Claude Desktop, or MCP Inspector) connects over `stdio`.
3. The client reads each tool's **name, type hints, and docstring** to know how to call it.
4. When a user asks a question, the client calls your tools and uses the returned JSON.

## Project structure

Each folder has one clear responsibility:

```text
src/job_finder_mcp/
├── main.py                    # Creates the FastMCP server and registers all tools
├── config/
│   └── settings.py            # Loads environment variables from .env
├── models/
│   ├── job.py                 # Job dataclass (standard shape for every job listing)
│   └── resume.py              # ResumeProfile dataclass + to_search_filters()
├── services/                  # External integrations & reusable business logic
│   ├── pdf_parser.py          # Extract plain text from a PDF (PyMuPDF)
│   ├── llm_analyzer.py        # Send resume text to OpenAI -> ResumeProfile
│   ├── job_api.py             # Search & cache jobs via Apify (safe defaults if unset)
│   └── job_scraper.py         # Placeholder for scraping a single job URL
├── tools/                     # Thin MCP tool functions exposed to clients
│   ├── analyze_resume.py      # PDF -> LLM -> profile + suggested_filters
│   ├── search_jobs.py         # Search jobs with query, location, limit
│   ├── filter_jobs.py         # Filter jobs by location, remote flag, and keywords
│   ├── get_job_details.py     # Fetch cached details for a job ID or URL
│   └── recommend_jobs.py      # Full pipeline: PDF -> LLM -> search -> filter
└── utils/
    └── helpers.py             # Small text helper functions
```

## Data flow

```text
Resume PDF
   │
   ▼  services/pdf_parser.py (PyMuPDF)
Plain Text
   │
   ▼  services/llm_analyzer.py (OpenAI JSON output)
ResumeProfile (models/resume.py)
   │
   ▼  profile.to_search_filters()
{ query, location, remote, keywords }
   │
   ▼  services/job_api.py (Apify)  ──►  caches jobs for get_job_details()
Normalized Job list (models/job.py)
   │
   ▼  tools/filter_jobs.py
Filtered matching jobs
```

## Available MCP tools

| Tool | What it does |
| --- | --- |
| `analyze_resume(pdf_path)` | Reads a PDF resume, analyzes it with OpenAI, and returns `profile` and `suggested_filters`. |
| `search_jobs(query, location="", limit=20)` | Searches job listings via `JobAPI`. |
| `filter_jobs(jobs, location="", remote=None, keywords=None)` | Filters a list of job dictionaries locally. |
| `get_job_details(job_id)` | Returns full details for a job ID or URL (from recent search cache). |
| `recommend_jobs_from_pdf(pdf_path, limit=20, remote_only=None)` | Runs the full PDF → LLM → search → filter workflow in one call. |

## Setup

```bash
uv sync
cp .env.example .env
```

Fill in `.env`:

- `OPENAI_API_KEY`: required to analyze resume PDFs with the LLM.
- `OPENAI_MODEL`: optional (defaults to `gpt-4o-mini`).
- `APIFY_TOKEN` and `APIFY_ACTOR_ID`: optional; required when you want live job search results from Apify.

## Run & Test

Run unit tests (no API keys needed):

```bash
uv run pytest
```

Run the MCP server (over stdio):

```bash
uv run job-finder-mcp
```

Inspect tools interactively in the MCP Inspector:

```bash
uv run mcp dev src/job_finder_mcp/main.py
```
