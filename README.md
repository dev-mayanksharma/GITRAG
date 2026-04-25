# GITRAG

A RAG-based tool to understand any GitHub repository — its structure, logic, and codebase — without exposing raw source code.

---

## What it does

- Understands the file and folder structure of a repository
- Lets you ask questions about how the code works
- Explains logic and relationships between files
- Keeps your code private — nothing is exposed externally
- Works on both public and private repositories

---

## Architecture

### Flow

```
GitHub Repo URL
      │
      ▼
 [ Cloner ]  ──── Clones the repository locally
      │
      ▼
 [ Loader ]  ──── Reads all files from the cloned repo
      │
      ▼
 [ Chunker ] ──── Splits code into meaningful chunks using Tree-sitter (AST-aware)
      │
      ▼
 [ Embedder ] ─── Converts chunks into vector embeddings (BAAI/bge-small-en-v1.5)
      │
      ▼
 [ Qdrant ]  ──── Stores and indexes all embeddings
      │
      ▼
 [ Retriever ] ── On query, fetches the most relevant chunks via vector search
      │
      ▼
 [ Prompt Builder ] ── Constructs a grounded prompt from retrieved chunks
      │
      ▼
 [ Gemini LLM ] ─── Generates the final answer
      │
      ▼
 [ Streamlit UI ] ── Displays the response to the user
```

### Component Overview

| Component        | Role                                                         |
|------------------|--------------------------------------------------------------|
| `cloner.py`      | Clones the target GitHub repository locally                  |
| `loader.py`      | Reads and filters files from the cloned repo                 |
| `chunker3.py`    | Splits code into AST-aware chunks using Tree-sitter          |
| `formatter.py`   | Formats chunks with metadata before embedding                |
| `model.py`       | Loads the embedding model (BAAI/bge-small-en-v1.5)           |
| `pipeline.py`    | Orchestrates the full ingestion pipeline                     |
| `qdrant_store.py`| Stores and indexes embeddings in Qdrant                      |
| `search.py`      | Runs vector similarity search on user queries                |
| `memory.py`      | Manages conversation memory across turns                     |
| `prompt_builder.py` | Builds LLM prompt from retrieved chunks                   |
| `answer.py`      | Sends prompt to Gemini and returns the response              |
| `app.py`         | Streamlit frontend for user interaction                      |

---

## Tech Stack

| Component  | Tool                   |
|------------|------------------------|
| Framework  | LangChain              |
| Vector DB  | Qdrant                 |
| LLM        | Gemini                 |
| Embeddings | BAAI/bge-small-en-v1.5 |
| Chunking   | Tree-sitter            |
| Frontend   | Streamlit              |

---

## Chunking Strategy — Tree-sitter

Most RAG systems split code by lines or character count. GITRAG uses **Tree-sitter** — a parser that understands code structure at the syntax level.

### What Tree-sitter does differently

Tree-sitter parses source code into an **Abstract Syntax Tree (AST)** — a structured representation of the code's actual meaning, not just its text. Instead of blindly cutting code every N characters, it identifies meaningful boundaries like functions, classes, and blocks.

### Why this matters

| Naive Chunking (line/char split) | Tree-sitter Chunking (AST-aware) |
|----------------------------------|----------------------------------|
| May cut a function in half       | Always preserves complete functions and classes |
| No awareness of code structure   | Understands language syntax      |
| Same logic for all file types    | Language-specific parsing        |
| Retrieval fetches broken fragments | Retrieval fetches complete, meaningful units |

### How it works in GITRAG

1. Each file is parsed by Tree-sitter using its language-specific grammar
2. The AST is traversed to identify top-level nodes — functions, classes, methods
3. Each node is extracted as a self-contained chunk with its full context intact
4. These chunks are then formatted, embedded, and stored in Qdrant

This means when you ask *"What does this function do?"*, the retriever returns the **entire function** — not a partial snippet cut off mid-logic.

---

## Prerequisites

- Python 3.9+
- Qdrant running locally or on cloud
- Gemini API key

---

## Setup

**1. Clone the repo**

```bash
git clone https://github.com/your-username/gitrag.git
cd gitrag
```

**2. Create a virtual environment**

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Set up environment variables**

Create a `.env` file in the root:

```env
GEMINI_API_KEY=your_gemini_api_key
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=your_qdrant_api_key   # if using Qdrant cloud
```

**5. Start Qdrant (if running locally)**

```bash
docker run -p 6333:6333 qdrant/qdrant
```

---

## Usage

**Step 1 — Ingest a repository**

```bash
python run/main.py
```

Clones the target repo, chunks the code using Tree-sitter, embeds it, and stores it in Qdrant.

**Step 2 — Run the retrieval pipeline**

```bash
python run/main2.py
```

Loads the stored embeddings and sets up the retrieval pipeline.

**Step 3 — Launch the frontend**

```bash
streamlit run run/app.py
```

Opens a Streamlit UI where you can ask questions about the repository.

---

## Example Queries

- *"What does the `src/embedder` module do?"*
- *"How is the repository cloned and processed?"*
- *"Explain the flow from ingestion to retrieval."*
- *"What are the main components and how do they interact?"*

---

## Project Structure

```
gitrag/
├── run/
│   ├── app.py                     # Streamlit frontend
│   ├── main.py                    # Ingestion pipeline entry point
│   └── main2.py                   # Retrieval pipeline entry point
└── src/
    ├── embedder/
    │   ├── formatter.py           # Formats code chunks before embedding
    │   ├── loader.py              # Loads files from the cloned repo
    │   ├── model.py               # Embedding model setup
    │   ├── pipeline.py            # End-to-end embedding pipeline
    │   └── qdrant_store.py        # Qdrant storage and indexing
    ├── ingestion/
    │   ├── chunker3.py            # Tree-sitter based AST-aware chunking
    │   └── cloner.py              # GitHub repo cloning
    ├── llm/
    │   ├── answer.py              # LLM answer generation
    │   └── prompt_builder.py      # Prompt construction
    └── retriever/
        ├── memory.py              # Conversation memory
        ├── retrieval_pipeline.py  # Full retrieval flow
        └── search.py              # Qdrant vector search
```

---

## Notes

- Raw source code is chunked, embedded, and stored in Qdrant — it is never sent to any third party as-is
- Gemini only receives relevant retrieved chunks, not the full codebase
- Tree-sitter ensures every chunk is syntactically complete — no broken fragments
- You can run everything locally for full privacy

---

## License

MIT