import os
from dotenv import load_dotenv

load_dotenv('data/.env')

class Config:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./chroma_db")
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    COLLECTION_NAME = "insurance_policies"
