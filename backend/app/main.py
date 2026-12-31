from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from pydantic import BaseModel
from typing import Literal
from langchain_ollama import OllamaEmbeddings, ChatOllama
from app.db import engine

app = FastAPI()
writer = ChatOllama(model="llama3.2:3b", temperature=0)
model = OllamaEmbeddings(model="nomic-embed-text")


@app.get("/health")
def health():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
    return {"status" : "ok", "database" : "connected"}

@app.get("/applications")
def list_applications():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT ROW_NUMBER() OVER (ORDER BY id) AS number, * FROM applications ORDER BY id"))
        return result.mappings().all()

class NewJob(BaseModel):
    company: str
    role: str
    notes: str | None = None

@app.post("/applications")
def add_applications(job: NewJob):
    with engine.begin() as connection:
        connection.execute(
            text("INSERT INTO applications (company, role, status, notes) VALUES (:company, :role, 'ongoing', :notes)"),
            {"company": job.company, "role": job.role, "notes": job.notes},
        )
        return {"message": "Job saved"}

class StatusChange(BaseModel):
    status: Literal["ongoing", "successful", "rejected"] | None = None
    notes: str | None = None

@app.patch("/applications/{job_id}")
def update_applications(job_id: int, change: StatusChange):
    with engine.begin() as connection:
        result = connection.execute(
            text("UPDATE applications SET status = COALESCE(:status, status), notes = COALESCE(:notes, notes) WHERE id = :job_id"),
            {"status": change.status, "job_id": job_id, "notes": change.notes},
        )
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Job not found")
    return {"message": "Status updated!"}

@app.delete("/applications/{job_id}")
def delete_application(job_id: int):
    with engine.begin() as connection:
        result = connection.execute(
            text("DELETE FROM applications WHERE id = :job_id"),
            {"job_id": job_id},
        )
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Job not found")
    return {"message": "Job deleted!"}

@app.get("/applications/{job_id}")
def get_application(job_id: int):
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT * FROM applications WHERE id = :job_id"),
            {"job_id": job_id},
        )
        job = result.mappings().first()
        if job is None:
            raise HTTPException(status_code=404, detail="Job not found")
        return job

@app.get("/stats")
def get_stats():
    with engine.connect() as connection:
            result = connection.execute(
                text("""
                SELECT 
                     COUNT(*) as total,
                     COUNT(*) FILTER(WHERE status ='ongoing') as ongoing,
                     COUNT(*) FILTER(WHERE status ='successful') as successful,
                     COUNT(*) FILTER(WHERE status ='rejected') as rejected
                     from applications""")
            )

            return result.mappings().first()

@app.get("/search")
def search_resume(job: str):
    numbers = model.embed_query(job)
    with engine.connect() as connection:
            result = connection.execute(
                text("SELECT content, embedding <=> :numbers AS distance FROM resume_chunks ORDER BY distance LIMIT 2"),
                {"numbers": str(numbers)},
            )
            return result.mappings().all()

@app.get("/cover-letter")
def write_cover_letter(job: str):
    rows = search_resume(job)
    facts = [row["content"] for row in rows]
    prompt = f"""Write a cover letter for me.

The job ad (this is what THEY want, not what I have done):
{job}

The only things I have done:
{facts}

Rules:
- Say which job I am applying for, then describe what I have done.
- Never say I have something from the job ad unless it is in the list of things I have done.
- Do not say how skilled, experienced or confident I am.
- Write 3 to 5 short sentences in plain English.
- Start with "Dear Hiring Manager," and end with "Kind regards,"
- Reply with the letter only."""
    answer = writer.invoke(prompt)
    return {"facts_used": facts, "cover_letter": answer.content}
