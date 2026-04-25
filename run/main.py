# main.py

import os
import json
import shutil

from src.ingestion.cloner import clone_repo
from src.ingestion.chunker3 import generate_chunks

from src.embedder.loader import load_chunks
from src.embedder.formatter import format_chunk
from src.embedder.model import get_model

from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct


# -----------------------------
# CONFIG
# -----------------------------
TARGET_REPO_DIR = "target_repo"
CHUNKS_DIR = "data_chunks"
QDRANT_PATH = "data/qdrant_db"
COLLECTION = "github_chunks"


# -----------------------------
# HELPERS
# -----------------------------
def prepare_folders():
    os.makedirs(CHUNKS_DIR, exist_ok=True)
    os.makedirs("data", exist_ok=True)


def move_repo_to_target(repo_path):
    """
    Cloned repo ko target_repo folder me move karega
    """
    if os.path.exists(TARGET_REPO_DIR):
        shutil.rmtree(TARGET_REPO_DIR)

    shutil.move(repo_path, TARGET_REPO_DIR)


def ingest_repo(repo_url: str):
    repo_url = repo_url.strip()

    if not repo_url:
        raise ValueError("Repo URL required.")

    prepare_folders()

    # -----------------------------------
    # STEP 1: Clone Repo
    # -----------------------------------
    repo_data = clone_repo(repo_url)

    repo_name = repo_data["repo_name"]
    repo_path = repo_data["repo_path"]

    print(f"\nRepo cloned: {repo_name}")

    # -----------------------------------
    # STEP 2: Move to target_repo
    # -----------------------------------
    move_repo_to_target(repo_path)

    print("Moved to target_repo/")

    # -----------------------------------
    # STEP 3: Chunking
    # -----------------------------------
    print("Chunking started...")

    chunks = generate_chunks(TARGET_REPO_DIR)

    json_path = f"{CHUNKS_DIR}/{repo_name}_chunks.json"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)

    print("Chunks saved at:", json_path)
    print("Total chunks:", len(chunks))

    # -----------------------------------
    # STEP 4: Reload JSON (Approach B)
    # -----------------------------------
    chunks = load_chunks(json_path)

    # -----------------------------------
    # STEP 5: Embeddings
    # -----------------------------------
    print("Loading embedding model...")

    model = get_model()

    texts = [format_chunk(chunk) for chunk in chunks]

    embeddings = model.encode(texts)

    print("Embeddings created:", len(embeddings))

    # -----------------------------------
    # STEP 6: Store in Qdrant
    # -----------------------------------
    client = QdrantClient(path=QDRANT_PATH)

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

    print("\nDONE")
    print("Stored in Qdrant:", len(points))

    return {
        "repo_name": repo_name,
        "chunks_path": json_path,
        "total_chunks": len(chunks),
        "stored_points": len(points)
    }


# -----------------------------
# MAIN PIPELINE
# -----------------------------
def ingest_pipeline():
    repo_url = input("Enter GitHub Repo URL: ").strip()
    ingest_repo(repo_url)


# -----------------------------
# ENTRYPOINT
# -----------------------------
def main():
    print("=== Full RAG Ingestion Pipeline ===")
    ingest_pipeline()


if __name__ == "__main__":
    main()