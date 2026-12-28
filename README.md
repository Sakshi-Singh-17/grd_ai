# 🎓 GRD AI – University Admission Assistant

An AI-powered multilingual admission assistant designed for **GRD Uttarakhand University**. It helps students and parents explore university programs, understand admission requirements, and find relevant admission information through an interactive AI chatbot.

The project uses **Retrieval-Augmented Generation (RAG)** to retrieve relevant information from university website content and PDF documents before generating responses using Google's Gemini API.

## 🚀 Features

- **AI-Powered Chatbot:** Provides admission-related responses using Google Gemini.
- **Multilingual Support:** Supports English, Hindi, and Hinglish.
- **RAG-Based Retrieval:** Retrieves relevant information from university website and PDF content using ChromaDB.
- **Explore Programs:** Helps students discover available courses and eligibility information.
- **Fee Structure:** Answers fee-related queries when verified information is available.
- **Scholarships:** Provides available scholarship information from the knowledge base.
- **Admission Guide:** Helps students understand the admission process and required documents.
- **Interactive Sidebar:** Provides topic-based navigation.
- **Markdown Support:** Displays structured AI responses with formatted text, lists, and tables.

## 🛠️ Tech Stack

### Frontend
- React.js
- Vite
- JavaScript
- CSS
- React Markdown
- Remark GFM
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
3. Backend retrieves relevant information from ChromaDB.
4. Retrieved university context is passed to the Gemini API.
5. Gemini generates a response based on the retrieved context.
6. The response is returned to the frontend and displayed in the chatbot.

## 📁 Project Structure

```text
grd_ai/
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

*Note: The structure above shows the main project files. Additional local files may also be present.*

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Sakshi-Singh-17/grd_ai.git

cd grd_ai
```

### 2. Backend Setup

```bash
cd backend

python -m venv venv
```

Activate the virtual environment.

**Windows:**
```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file inside the `backend` directory.

Add your Gemini configuration:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

**Security:** Never upload your actual `.env` file or API key to GitHub.

### 4. Build the Vector Database

Run this command from the `backend` directory:

```bash
python build_database.py
```

This process:

- Loads website content from JSONL files.
- Loads extracted PDF content.
- Splits content into smaller text chunks.
- Generates embeddings using Sentence Transformers.
- Stores the embeddings in ChromaDB.

The vector database is generated locally in:

```text
backend/chroma_db/
```

### 5. Start the Backend Server

```bash
uvicorn main:app --reload
```

Backend URL:

http://127.0.0.1:8000

API Documentation:

http://127.0.0.1:8000/docs

### 6. Frontend Setup

Open a new terminal from the project root:

```bash
cd frontend

npm install

npm run dev
```

Open the local URL displayed by Vite, usually:

http://localhost:5173

## 🔐 Environment Variables

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | Google Gemini API key |
| `GEMINI_MODEL` | Gemini model identifier |

## 📚 Knowledge Base

The assistant uses university-related information collected from:

- Official website: [GRD Uttarakhand University](https://grdedu.in/)
- University PDF documents.
- Extracted website and document content stored in JSONL format.

The knowledge base is used for retrieving relevant context before generating AI responses.

Information availability depends on the collected and indexed documents. Important admission details, fees, eligibility, and deadlines should be confirmed with the university.

## 🔮 Future Improvements

- Student admission enquiry management.
- Database integration for student enquiries.
- Improved document retrieval and source citations.
- Admin dashboard for knowledge-base management.
- Frontend and backend deployment.
- Response accuracy evaluation and testing.

## 👩‍💻 Developer

**Sakshi Singh**

B.Tech – Computer Science and Engineering (AI & ML)

GitHub: [Sakshi-Singh-17](https://github.com/Sakshi-Singh-17)

**Project Repository:** [GRD AI – University Admission Assistant](https://github.com/Sakshi-Singh-17/grd_ai)

---

⭐ If you find this project useful, consider giving the repository a star.
