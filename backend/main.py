
import traceback

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from services.ai_service import generate_ai_response

app = FastAPI(
    title="GRD AI Admission Assistant",
    description="AI-powered admission assistant for GRD Uttarakhand University",
    version="1.0.0"
)

ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:5174",
    "https://grd-ai.vercel.app"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    language: str = "English"


@app.get("/")
def home():
    return {
        "message": "Welcome to GRD AI Admission Assistant",
        "status": "Backend is running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "GRD AI",
        "backend": "FastAPI"
    }


@app.post("/api/chat")
def chat(request: ChatRequest):

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    if request.language not in ["English", "Hindi", "Hinglish"]:
        raise HTTPException(
            status_code=400,
            detail="Unsupported language."
        )

    try:
        answer = generate_ai_response(
            request.message,
            request.language
        )

        return {
            "success": True,
            "question": request.message,
            "language": request.language,
            "answer": answer
        }

    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail="Gemini API key is not configured."
        )

    except Exception as e:
        print("AI SERVICE ERROR:", repr(e))
        traceback.print_exc()

        raise HTTPException(
            status_code=502,
            detail="AI service is temporarily unavailable. Please try again."
        )
