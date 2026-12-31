from langchain_ollama import OllamaEmbeddings
from sqlalchemy import text

model = OllamaEmbeddings(model="nomic-embed-text")
from app.db import engine



resume = [
    "Built a job application tracker API with Python and FastAPI",
    "Designed a PostgreSQL database and ran it in Docker",
    "Wrote SQL queries to add, update, delete and count job applications",
    "Used Alembic migrations to change database tables without losing data",
    "Validated API input with Pydantic",
    "Built a semantic search over resume text using embeddings and pgvector",
    "Ran AI models locally with Ollama",
]


with engine.begin() as connection:
    connection.execute(text("DELETE FROM resume_chunks"))
    for line in resume:
        numbers = model.embed_query(line)
        connection.execute(
            text("INSERT INTO resume_chunks (content, embedding) VALUES (:content, :embedding)"),
            {"content": line, "embedding" : str(numbers)},
        )

print("Resume Saved")