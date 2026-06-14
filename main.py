from fastapi import FastAPI
from pydantic import BaseModel
from sec_fetcher import fetch_10k_text
from document_processor import process_document
from rag_engine import answer_question

app = FastAPI()

class CompanyRequest(BaseModel):
    company_name: str

class QuestionRequest(BaseModel):
    collection_name: str
    question: str

@app.get("/")
def root():
    return {"message": "Financial Report RAG API is running"}

@app.post("/load")
def load_company(request: CompanyRequest):
    entity_name, text, ticker = fetch_10k_text(request.company_name)
    if not text:
        return {"error": "Could not fetch filing for this company"}
    collection_name = process_document(entity_name, text)
    return {
        "entity_name": entity_name,
        "ticker": ticker,
        "collection_name": collection_name,
        "message": "Company loaded successfully"
    }

@app.post("/ask")
def ask_question(request: QuestionRequest):
    answer = answer_question(request.collection_name, request.question)
    return {"answer": answer}