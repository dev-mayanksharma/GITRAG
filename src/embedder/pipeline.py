from loader import load_chunks
from formatter import format_chunk
from model import get_model

from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct

client = QdrantClient(path="data/qdrant_db")

COLLECTION = "github_chunks"

chunks = load_chunks("data/chunks.json")
model = get_model()

texts = [format_chunk(chunk) for chunk in chunks]
embeddings = model.encode(texts)

client.recreate_collection(
    collection_name=COLLECTION,
    vectors_config=VectorParams(
        size=len(embeddings[0]),
        distance=Distance.COSINE
    )
)

points = []

for i, chunk in enumerate(chunks):
    points.append(
        PointStruct(
            id=i,
            vector=embeddings[i].tolist(),
            payload=chunk
        )
    )

client.upsert(
    collection_name=COLLECTION,
    points=points
)

print("Stored:", len(points))