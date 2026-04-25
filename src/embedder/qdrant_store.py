from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct

def get_client():
    return QdrantClient(path="data/qdrant_db")

COLLECTION = "github_chunks"