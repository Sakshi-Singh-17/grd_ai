# 🎓 GRD AI – University Admission Assistant

An AI-powered University Admission Assistant designed for **GRD Uttarakhand University** to help students and parents access admission-related information through an interactive multilingual chatbot.

The system uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from university website content and PDF documents before generating responses using Google's Gemini API.

## 🚀 Features

- **AI-Powered Chatbot:** Answers university-related queries using Gemini AI.
- **Multilingual Support:** English, Hindi and Hinglish.
- **RAG-Based Knowledge Retrieval:** Retrieves relevant information from university website and PDF documents.
- **Course Information:** Helps students explore available programs and eligibility.
- **Admission Guidance:** Provides admission process and document-related information.
- **Fee Structure:** Answers fee-related queries when verified information is available.
- **Scholarship Information:** Helps students understand available scholarship information.
- **Interactive UI:** Sidebar navigation, chat interface and Markdown-rendered responses.

## 🛠️ Tech Stack

### Frontend
- React.js
- Vite
- JavaScript
- CSS
- React Markdown
- Lucide React

### Backend
- Python
- FastAPI
- Google Gemini API
- ChromaDB
- Sentence Transformers
- PyPDF
- BeautifulSoup
- Requests

## 🧠 System Architecture

1. Student enters a question through the React frontend.
2. Frontend sends the question to the FastAPI backend.
3. ChromaDB retrieves relevant university information.
4. Retrieved context is passed to the Gemini API.
5. Gemini generates a response based on the retrieved information.
6. The answer is displayed in the chatbot interface.

## 📁 Project Structure

```text
GRD-AI-Admission-Agent/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Sidebar.jsx
│   │   │   └── ChatWindow.jsx
│   │   ├── app.jsx
│   │   └── ...
│   ├── package.json
│   └── ...
│
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── README.md
│   ├── .env.example
│   ├── build_database.py
│   │
│   ├── services/
│   │   ├── ai_service.py
│   │   ├── vector_service.py
│   │   ├── pdf_service.py
│   │   └── website_service.py
│   │
│   └── knowledge/
│       ├── website_content.jsonl
│       └── pdf_content.jsonl
│
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/GRD-AI-Admission-Agent.git

cd GRD-AI-Admission-Agent
```

### 2. Backend Setup

```bash
cd backend

python -m venv venv
```

Activate virtual environment:

**Windows:**
```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file inside the backend folder.

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Never upload your actual API key to GitHub.

### 4. Build Vector Database

```bash
python build_database.py
```

This process:
- Loads university website content.
- Loads extracted PDF content.
- Splits text into smaller chunks.
- Generates embeddings using Sentence Transformers.
- Stores vectors in ChromaDB.

The vector database is generated locally inside `backend/chroma_db/`.

### 5. Start Backend Server

```bash
uvicorn main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API Documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Frontend Setup

Open a new terminal:

```bash
cd frontend

npm install

npm run dev
```

Open the local URL displayed by Vite, usually:

```text
http://localhost:5173
```

## 🔐 Environment Variables

| Variable | Description |
|---|---|
| GEMINI_API_KEY | Google Gemini API key |
| GEMINI_MODEL | Gemini model name |

## 📚 Knowledge Base

The assistant uses university information collected from:

- Official GRD University website: https://grdedu.in/
- University PDF documents.
- Extracted website and document content stored in JSONL format.

Information availability depends on the collected and indexed source documents. Important admission details should be verified with the university.

## 🔮 Future Improvements

- Student admission enquiry management.
- Database integration for student queries.
- Improved document retrieval and source citations.
- Admin dashboard for knowledge-base management.
- Deployment of frontend and backend.
- Improved response accuracy and evaluation.

## 👩‍💻 Developer

**Sakshi Singh**

B.Tech Computer Science and Engineering (AI & ML)

GitHub: https://github.com/Sakshi-Singh-17

---

⭐ If you find this project useful, consider giving the repository a star.
