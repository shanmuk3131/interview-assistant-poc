import time

from contextlib import asynccontextmanager

from fastapi import FastAPI
from .pdf_loader import read_pdfs
from .vector_store import load_vector_store, create_vector_store
from .rag_pipeline import retrieve, generate_answer

from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request
from pydantic import BaseModel

PDF_PATHS = [
    "data/Python_Interview_Notes.pdf",
    "data/AWS_Interview_Notes.pdf",
    "data/Docker_Interview_Notes.pdf",
    "data/Generative_AI_Interview_Notes.pdf",
    "data/Python Interview Questions_ Internals.pdf"
]


# -------- Lifespan Handler --------
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting up RAG system...")

    try:
        index, chunks = load_vector_store()
        print("Loaded existing vector store.")
    except Exception:
        print("Creating new vector store...")
        documents = read_pdfs(PDF_PATHS)
        index, chunks = create_vector_store(documents)

    # Store in app state
    app.state.index = index
    app.state.chunks = chunks

    yield  # Application runs here

    print("Shutting down RAG system...")


app = FastAPI(lifespan=lifespan)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


@app.get("/")
async def serve_ui(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


class QuestionRequest(BaseModel):
    question: str


pdf_paths = [
    "data/Python_Interview_Notes.pdf",
    "data/AWS_Interview_Notes.pdf",
    "data/Docker_Interview_Notes.pdf",
    "data/Generative_AI_Interview_Notes.pdf",
    "data/Python Interview Questions_ Internals.pdf"
]

documents = read_pdfs(pdf_paths)

chunks = documents
# for c in chunks:
#     print(c)
# index = load_or_create_index(chunks)


@app.post("/ask")
async def ask(request: QuestionRequest):
    question = request.question

    total_start = time.time()

    retrieval_start = time.time()
    retrieved_chunks = retrieve(
        question,
        app.state.index,
        app.state.chunks
    )
    retrieval_time = time.time() - retrieval_start

    generation_start = time.time()
    answer = generate_answer(question, retrieved_chunks)
    generation_time = time.time() - generation_start

    total_time = time.time() - total_start

    sources = list(set(
        f'{chunk["source"]} (page {chunk["page"]})'
        for chunk in retrieved_chunks
    ))

    return {
        "answer": answer,
        "sources": sources,
        "metrics": {
            "retrieval_time_sec": round(retrieval_time, 4),
            "generation_time_sec": round(generation_time, 4),
            "total_time_sec": round(total_time, 4)
        }
    }