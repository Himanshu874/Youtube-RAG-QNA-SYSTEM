# YouTube RAG (Retrieval-Augmented Generation) Application

A full-stack application that allows users to ingest YouTube videos, extract transcripts, and ask questions about the video content using AI-powered retrieval and generation.

## Overview

This project consists of two main components:
- **Backend**: FastAPI server with RAG capabilities using LangChain, HuggingFace models, and FAISS vector store
- **Frontend**: Next.js 16 application with a modern UI for video ingestion and chat interface

## Features

-  YouTube video transcript extraction (supports multiple languages with auto-translation)
-  Semantic search using FAISS vector database
-  AI-powered question answering using Mistral-7B-Instruct model
-  Interactive chat interface
-  Multi-language support with automatic translation to English
-  Fast and efficient retrieval with sentence transformers

## Tech Stack

### Backend
- **Framework**: FastAPI
- **LLM**: Mistral-7B-Instruct-v0.2 (via HuggingFace)
- **Embeddings**: sentence-transformers/all-MiniLM-L6-v2
- **Vector Store**: FAISS
- **Libraries**: LangChain, youtube-transcript-api, deep-translator

### Frontend
- **Framework**: Next.js 16 (React 19)
- **Styling**: Tailwind CSS 4
- **HTTP Client**: Axios
- **UI**: Modern dark theme with responsive design

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI application and endpoints
│   │   ├── ingest.py        # YouTube video ingestion logic
│   │   ├── query.py         # RAG query and retrieval logic
│   │   └── utils.py         # Helper functions (transcript, translation)
│   ├── data/
│   │   └── docs/            # FAISS vector store storage
│   ├── venv/                # Python virtual environment (not in git)
│   └── requirements.txt     # Python dependencies
│
└── frontend/
    ├── src/
    │   └── app/
    │       ├── page.jsx           # Video ingestion page
    │       ├── chat/
    │       │   └── page.jsx       # Chat interface
    │       ├── layout.jsx         # Root layout
    │       └── globals.css        # Global styles
    ├── node_modules/              # NPM dependencies (not in git)
    ├── package.json
    └── next.config.mjs
```

## Prerequisites

- Python 3.8+
- Node.js 18+
- npm or yarn
- HuggingFace API token (free tier available)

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
   - **Windows**:
     ```bash
     venv\Scripts\activate
     ```
   - **macOS/Linux**:
     ```bash
     source venv/bin/activate
     ```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Create a `.env` file in the backend directory:
```env
HUGGINGFACEHUB_ACCESS_TOKEN=your_huggingface_token_here
```

6. Start the backend server:
```bash
uvicorn app.main:app --reload
```

The backend will run on `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies (this will create the `node_modules` folder):
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will run on `http://localhost:3000`

## Usage

1. **Ingest a Video**:
   - Open `http://localhost:3000` in your browser
   - Paste a YouTube URL
   - Click "Ingest Video" to process the transcript
   - Wait for the success message

2. **Ask Questions**:
   - You'll be automatically redirected to the chat page
   - Type your question about the video content
   - Get AI-generated answers based on the transcript

## API Endpoints

### Backend API

- `GET /` - Health check
- `POST /ingest` - Ingest a YouTube video
  ```json
  {
    "url": "https://www.youtube.com/watch?v=VIDEO_ID"
  }
  ```
- `POST /query` - Ask a question about the ingested video
  ```json
  {
    "question": "What is the main topic of the video?"
  }
  ```

## How It Works

1. **Ingestion Phase**:
   - Extracts video ID from YouTube URL
   - Fetches transcript (English or auto-translates from other languages)
   - Splits transcript into chunks (1000 chars with 200 overlap)
   - Creates embeddings using sentence-transformers
   - Stores vectors in FAISS index

2. **Query Phase**:
   - User asks a question
   - Question is embedded using the same model
   - FAISS retrieves top 4 most relevant chunks
   - Context + question sent to Mistral-7B model
   - AI generates answer based only on the transcript context

## Environment Variables

### Backend (.env)
```env
HUGGINGFACEHUB_ACCESS_TOKEN=your_token_here
```

## Notes

- The `venv` folder in the backend contains the Python virtual environment and should not be committed to git
- The `node_modules` folder in the frontend contains NPM packages and should not be committed to git
- FAISS indexes are stored in `backend/data/docs/` directory
- The application uses free HuggingFace models (no API costs)
- Translation is handled automatically for non-English videos

## Troubleshooting

- **Backend won't start**: Ensure virtual environment is activated and all dependencies are installed
- **Frontend won't start**: Delete `node_modules` and `.next` folders, then run `npm install` again
- **CORS errors**: Check that backend is running on port 8000 and frontend on port 3000
- **Translation errors**: The app will fall back to original text if translation fails
- **No transcript available**: Some videos have transcripts disabled by the creator

## Future Enhancements

- Support for multiple video ingestion
- Chat history persistence
- Video metadata display
- Export Q&A sessions
- Support for other video platforms

## License

This project is open source and available for educational purposes.
