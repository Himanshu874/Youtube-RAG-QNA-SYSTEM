import os
from pathlib import Path
from langchain_community.vectorstores import FAISS
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint, HuggingFaceEmbeddings
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda
from langchain_core.output_parsers import StrOutputParser

DATA_DIR = Path("data/docs")

class Retriever:
    def __init__(self):
        # Find the most recent FAISS index
        if not DATA_DIR.exists():
            raise RuntimeError("FAISS index not found. Please ingest a video first.")
        
        # Get all subdirectories (each video has its own directory)
        faiss_dirs = [d for d in DATA_DIR.iterdir() if d.is_dir()]
        if not faiss_dirs:
            raise RuntimeError("FAISS index not found. Please ingest a video first.")
        
        # Use the most recently created index
        vectorstore_path = max(faiss_dirs, key=os.path.getctime)
        
        embedding_model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        self.vector_store = FAISS.load_local(str(vectorstore_path), embedding_model, allow_dangerous_deserialization=True)
        self.retriever = self.vector_store.as_retriever(search_type='similarity', search_kwargs={'k':4})

        hf_token = os.getenv("HUGGINGFACEHUB_ACCESS_TOKEN")
        llm = HuggingFaceEndpoint(
            repo_id="mistralai/Mistral-7B-Instruct-v0.2",
            task="text-generation",
            max_new_tokens=512,
            temperature=0.7,
            top_p=0.95,
            repetition_penalty=1.1,
            huggingfacehub_api_token=hf_token,
            timeout=600
        )

        self.model = ChatHuggingFace(llm=llm)
        self.prompt = PromptTemplate(
            template="""
            You are a helpful assistant.
            Answer only from the provided transcript context.
            If context is insufficient, just say you don't know.

            {context}
            Question: {question}
            """,
            input_variables=['context', 'question']
        )

        # build chain
        self.parallel_chain = RunnableParallel({
            'context': self.retriever | RunnableLambda(lambda docs: "\n\n".join(doc.page_content for doc in docs)),
            'question': RunnablePassthrough()
        })
        self.parser = StrOutputParser()

    def query(self, question: str):
        main_chain = self.parallel_chain | self.prompt | self.model | self.parser
        return [main_chain.invoke(question)]
