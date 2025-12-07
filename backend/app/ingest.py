from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from .utils import extract_video_id, fetch_transcript

# Folder to save FAISS vector stores
DATA_DIR = Path("data/docs")
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Embedding model
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

def ingest_youtube(url: str):
    try:
        video_id = extract_video_id(url)
        transcript = fetch_transcript(video_id)  # Already returns English text

        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = splitter.create_documents([transcript])

        vector_store_path = DATA_DIR / video_id
        vector_store = FAISS.from_documents(chunks, embedding_model)
        vector_store.save_local(str(vector_store_path))

        return {"success": True, "message": f"Ingested and saved vector store: {vector_store_path}"}

    except Exception as e:
        print("Error in ingest_youtube:", str(e))
        return {"success": False, "error": str(e)}
