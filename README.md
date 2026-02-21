# AI Resume Screener

An AI-powered resume screening application that helps recruiters and hiring managers efficiently evaluate candidates against job requirements. The system uses advanced natural language processing and machine learning to analyze resumes, calculate compatibility scores, and provide intelligent insights.

## Features

- **PDF Resume Upload**: Parse and extract information from PDF resumes automatically
- **Job Description Upload**: Upload and process job descriptions to extract required skills and qualifications
- **Match Scoring**: Calculate compatibility scores between resumes and job descriptions based on:
  - Skills matching
  - Semantic similarity
  - Experience matching
  - Education alignment
- **AI Chat Interface**: Ask questions about candidates and get intelligent answers using RAG (Retrieval-Augmented Generation)
- **Resume Analysis**: Extract key information including skills, experience, education, and achievements

## Tech Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: Supabase (PostgreSQL)
- **AI/ML**: 
  - Google Gemini for LLM
  - Sentence Transformers for embeddings
- **PDF Processing**: pdfplumber, PyPDF2

### Frontend
- **Framework**: React 19 with TypeScript
- **UI Library**: Material UI (MUI)
- **Styling**: Tailwind CSS
- **State Management**: React hooks
- **HTTP Client**: Axios
- **Routing**: React Router DOM

## Project Structure

```
ai-resume-screening-main/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application entry point
│   │   ├── middleware/          # Custom middleware
│   │   ├── models/              # Pydantic schemas
│   │   ├── routes/
│   │   │   ├── chat.py          # RAG chat endpoints
│   │   │   ├── match.py         # Resume-job matching endpoints
│   │   │   └── upload.py        # File upload endpoints
│   │   ├── services/
│   │   │   ├── embeddings.py    # Sentence embedding service
│   │   │   ├── matcher.py       # Resume-job matching logic
│   │   │   ├── parser.py        # PDF parsing service
│   │   │   └── rag.py           # RAG service implementation
│   │   └── utils/
│   │       └── supabase_client.py
│   ├── requirements.txt         # Python dependencies
│   └── run.py                   # Backend startup script
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── pages/               # Page components
│   │   ├── services/            # API service layer
│   │   ├── types/               # TypeScript type definitions
│   │   ├── App.tsx              # Main app component
│   │   └── index.tsx            # React entry point
│   ├── package.json
│   └── public/
├── package-lock.json
└── README.md
```

## Prerequisites

- Node.js 18+ and npm
- Python 3.9+
- Supabase account (for database)
- Google Gemini API key

## Installation

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Create a `.env` file in the `backend` directory (see Environment Variables section)

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

## Environment Variables

### Backend (.env)

Create a `.env` file in the `backend` directory with the following variables:

```env
# Supabase Configuration
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_anon_key
SUPABASE_SERVICE_KEY=your_supabase_service_key_key

# Google Gemini API
GEMINI_API_KEY=your_gemini_api_key

# Pinecone (optional, for vector storage)
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX=your_pinecone_index

# Application
DEBUG=true
```

### Frontend

Create a `.env` file in the `frontend` directory:

```env
REACT_APP_API_URL=http://localhost:8000
REACT_APP_SUPABASE_URL=your_supabase_url
REACT_APP_SUPABASE_KEY=your_supabase_anon_key
```

## Running the Application

### Start Backend

```bash
cd backend
python run.py
```

The API will be available at `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`
- ReDoc Documentation: `http://localhost:8000/redoc`

### Start Frontend

```bash
cd frontend
npm start
```

The application will be available at `http://localhost:3000`

## API Endpoints

### Upload Routes

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/upload/resume` | Upload and parse a resume PDF |
| POST | `/api/upload/job` | Upload and parse a job description |

### Match Routes

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/match/score` | Calculate match score between resume and job |
| GET | `/api/match/{match_id}` | Get match details by ID |
| GET | `/api/match/debug/{resume_id}/{job_id}` | Debug endpoint for troubleshooting |

### Chat Routes

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat/ask` | Ask a question about a resume |
| GET | `/api/chat/history/{session_id}` | Get chat history |
| POST | `/api/chat/feedback` | Submit feedback on chat responses |

## Database Schema

### Tables

- **resumes**: Store uploaded resumes with extracted information
- **job_descriptions**: Store job descriptions with required skills
- **matches**: Store match scores and analysis results
- **chat_sessions**: Store chat history and feedback

## License

ISC License

## Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [Supabase](https://supabase.com/) - Open source Firebase alternative
- [Google Gemini](https://gemini.google.com/) - AI language model
- [React](https://react.dev/) - UI library
- [Material UI](https://mui.com/) - React component library
