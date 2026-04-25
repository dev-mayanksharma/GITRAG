from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer


class Retriever:
    def __init__(self, db_path="data/qdrant_db", collection="github_chunks"):
        self.client = QdrantClient(path=db_path)
        self.collection = collection
        self.model = SentenceTransformer(
    "BAAI/bge-small-en-v1.5",
    device="cpu"
)

    def search(self, query: str, top_k: int = 5):
        query = query.strip()

        if not query:
            return []

        top_k = min(top_k, 20)

        vector = self.model.encode(query).tolist()

        hits = self.client.query_points(
            collection_name=self.collection,
            query=vector,
            limit=top_k
        ).points

        results = []

        for hit in hits:
            payload = hit.payload

            results.append({
                "score": round(hit.score, 4),
                "file_path": payload.get("file_path"),
                "chunk_type": payload.get("chunk_type"),
                "name": payload.get("name"),
                "content": payload.get("content")
            })

        return results