from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from rag import answer_question


app = FastAPI(
    title="YouTube RAG API",
    description="Ask questions about YouTube videos using RAG",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QuestionRequest(BaseModel):
    question: str


@app.get("/")
def root():

    return {
        "message": "YouTube RAG API is running"
    }


@app.post("/ask")
def ask_question(request: QuestionRequest):

    answer = answer_question(
        request.question,
        []
    )

    return {
        "question": request.question,
        "answer": answer,
    }