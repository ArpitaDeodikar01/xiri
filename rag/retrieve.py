import chromadb
from sentence_transformers import SentenceTransformer
from config import Config

class PolicyRetrieval:
    def __init__(self):
        self.embedder = SentenceTransformer(Config.EMBEDDING_MODEL)
        self.client = chromadb.PersistentClient(path=Config.CHROMA_DB_PATH)
        self.collection = self.client.get_or_create_collection(Config.COLLECTION_NAME)
    
    def retrieve_clauses(self, query, n_results=5):
        query_embedding = self.embedder.encode([query])
        results = self.collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=n_results
        )
        return results['documents'][0] if results['documents'] else []
    
    def get_policy_clauses(self):
        clauses = {}
        clause_types = [
            "sum insured coverage limit",
            "waiting period initial coverage",
            "co-pay percentage deductible",
            "exclusions not covered",
            "sub limits specific coverage",
            "room rent limit accommodation",
            "coverage geography countries",
            "premium cost payment",
            "refund conditions policy",
            "claim conditions requirements"
        ]
        
        for clause_type in clause_types:
            clauses[clause_type] = self.retrieve_clauses(clause_type, n_results=3)
        
        return clauses
