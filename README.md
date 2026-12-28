
# GRD AI Admission Assistant - Backend

FastAPI backend for the GRD Uttarakhand University AI Admission Assistant.

## Tech Stack
- Python
- FastAPI
- Gemini API
- ChromaDB
- Sentence Transformers
- PyPDF

## Setup

### 1. Create virtual environment

python -m venv venv

### 2. Activate environment (Windows)

venv\Scripts\activate

### 3. Install dependencies

pip install -r requirements.txt

### 4. Configure environment variables

Create a `.env` file using `.env.example`.

Add your Gemini API key:

GEMINI_API_KEY=your_api_key

### 5. Start backend

uvicorn main:app --reload

## API Documentation

http://127.0.0.1:8000/docs
