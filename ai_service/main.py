from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from credit_analysis_graph import analyze_credit_request
from feature_dev_graph import start_feature_dev
import os

app = FastAPI(title="Credit AI Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CreditAnalysisRequest(BaseModel):
    income: float
    amount: float
    duration_months: int
    monthly_payment: float
    purpose: Optional[str] = "Non spécifié"
    credit_history: Optional[str] = "Non spécifié"
    employment_status: Optional[str] = "Non spécifié"


class CreditAnalysisResponse(BaseModel):
    recommendation: str
    reasoning: str
    risk_score: float
    confidence_level: str
    messages: list


class FeatureDevStartRequest(BaseModel):
    besoin: str
    thread_id: Optional[str] = None


class CodeChange(BaseModel):
    file_path: str
    content: str


class FeatureDevStartResponse(BaseModel):
    besoin: str
    user_story: str
    prd: str
    title: str
    code_changes: List[CodeChange]
    github_branch: str
    github_pr_url: str
    validation_status: str
    messages: List[str]


@app.get("/")
async def root():
    return {
        "service": "Credit AI Service (Credit Analysis + Feature Dev)",
        "status": "running",
        "technology": "LangGraph + Groq API"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/analyze", response_model=CreditAnalysisResponse)
async def analyze_credit(request: CreditAnalysisRequest):
    try:
        client_data = {
            "income": request.income,
            "amount": request.amount,
            "duration_months": request.duration_months,
            "monthly_payment": request.monthly_payment,
            "purpose": request.purpose,
            "credit_history": request.credit_history,
            "employment_status": request.employment_status
        }
        result = analyze_credit_request(client_data)
        return CreditAnalysisResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/feature-dev/start", response_model=FeatureDevStartResponse)
async def feature_dev_start(request: FeatureDevStartRequest):
    try:
        result = start_feature_dev(request.besoin, request.thread_id)
        return FeatureDevStartResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
