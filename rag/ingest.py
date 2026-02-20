import pdfplumber
import chromadb
from sentence_transformers import SentenceTransformer
from config import Config
import json

class PolicyIngestion:
    def __init__(self):
        self.embedder = SentenceTransformer(Config.EMBEDDING_MODEL)
        self.client = chromadb.PersistentClient(path=Config.CHROMA_DB_PATH)
        self.collection = self.client.get_or_create_collection(Config.COLLECTION_NAME)
    
    def extract_text_from_pdf(self, pdf_path):
        text = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() + "\n"
        return text
    
    def chunk_text(self, text, chunk_size=1000):
        chunks = []
        sentences = text.split('. ')
        current_chunk = ""
        
        for sentence in sentences:
            if len(current_chunk + sentence) < chunk_size:
                current_chunk += sentence + ". "
            else:
                chunks.append(current_chunk.strip())
                current_chunk = sentence + ". "
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def store_policy(self, policy_id, text):
        chunks = self.chunk_text(text)
        embeddings = self.embedder.encode(chunks)
        
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            self.collection.add(
                embeddings=[embedding.tolist()],
                documents=[chunk],
                ids=[f"{policy_id}_chunk_{i}"]
            )
    
    def process_pdf(self, pdf_path, policy_id):
        text = self.extract_text_from_pdf(pdf_path)
        self.store_policy(policy_id, text)
        return text
