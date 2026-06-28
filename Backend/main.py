from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from llm import get_ai_answer, generate_search_queries
from search import search_evidence
from verifier import verify

app = FastAPI(title="TruthLens AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve CSS & JS
app.mount("/static", StaticFiles(directory="Frontend"), name="static")


class Question(BaseModel):
    question: str


# Open website
@app.get("/")
def home():
    return FileResponse("Frontend/index.html")


# API
@app.post("/ask")
def ask(data: Question):
    question = data.question

    print("=" * 60)
    print("Question  :", question)

    # AI Answer
    ai_answer = get_ai_answer(question)
    print("AI Answer :", ai_answer)

    # If Gemini quota exceeded
    if ai_answer.startswith("Error"):
        return {
            "Question": question,
            "AI Answer": ai_answer,
            "Evidence": "",
            "Similarity Score": 0,
            "Verification": "LLM API Error"
        }

    # Search Queries
    queries = generate_search_queries(question, ai_answer)
    print("Queries   :", queries)

    # Evidence
    evidence = search_evidence(queries)
    print("Evidence  :", evidence[:300])

    # Verification
    result = verify(ai_answer, evidence)

    print("Score     :", result["aggregate_score"])
    print("Status    :", result["verification"])
    print("=" * 60)

    evidence_preview = (
        evidence[:800] + "..."
        if len(evidence) > 800
        else evidence
    )

    return {
        "Question": question,
        "Search Queries": queries,
        "AI Answer": ai_answer,
        "Evidence": evidence_preview,
        "Per Claim Scores": result["claims"],
        "Similarity Score": result["aggregate_score"],
        "Verification": result["verification"],
    }