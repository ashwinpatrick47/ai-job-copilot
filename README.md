# AI Job Copilot

A job application tracker that finds the most relevant parts of my resume for a job ad and drafts a cover letter from them.

**Status:** in progress. The API works; the web page is still to come.

## What it does

- Tracks job applications: add, view, update and delete
- Shows how many applications are ongoing, successful or rejected
- Searches my resume by meaning, not just matching words
- Drafts a cover letter using the resume lines it found

## How the cover letter works (RAG)

1. Each resume line is turned into an embedding (768 numbers) and stored in PostgreSQL.
2. The job ad is turned into an embedding too.
3. pgvector finds the closest resume lines.
4. Only those lines are given to a language model, which writes the letter.

The API also returns the resume lines it used, so the letter can be checked against them.

## Built with

- Python and FastAPI
- PostgreSQL with pgvector, running in Docker
- SQLAlchemy and Alembic
- LangChain and Ollama, with `nomic-embed-text` and `llama3.2:3b` running locally

## API

| Method | Address | What it does |
|---|---|---|
| GET | `/health` | Checks the database connection |
| GET | `/applications` | Lists all applications |
| POST | `/applications` | Adds an application |
| GET | `/applications/{job_id}` | Shows one application |
| PATCH | `/applications/{job_id}` | Updates the status or notes |
| DELETE | `/applications/{job_id}` | Deletes an application |
| GET | `/stats` | Counts applications by status |
| GET | `/search` | Finds the closest resume lines to a job |
| GET | `/cover-letter` | Drafts a cover letter |

## Next steps

- Match score with matched and missing skills
- Resume upload (PDF and Word)
- Automated tests
- React web page
- Full Docker setup and instructions for running it
