from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from .ingest import ingest_youtube
from .query import Retriever

load_dotenv()

app = FastAPI(title="YouTube RAG API", version="1.0")

retriever = None  # initialized after ingestion

# Try to load existing retriever on startup
@app.on_event("startup")
async def startup_event():
    global retriever
    try:
        retriever = Retriever()
    except:
        # No existing index, that's fine
        pass

class IngestRequest(BaseModel):
    url: str

class QueryRequest(BaseModel):
    question: str

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/ingest")
async def ingest(req: IngestRequest):
    try:
        global retriever
        retriever = None  # Clear old retriever first
        
        res = ingest_youtube(req.url)  # this should create FAISS index
        if not res.get("success"):
            raise HTTPException(status_code=500, detail=res.get("error"))
        
        retriever = Retriever()  # only create after ingestion
        return {"success": True, "message": "Video ingested successfully."}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/query")
async def query(req: QueryRequest):
    global retriever
    if retriever is None:
        raise HTTPException(status_code=400, detail="Please ingest a video first.")
    try:
        answers = retriever.query(req.question)
        return {"answers": answers}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return {"message": "Backend is running"}
