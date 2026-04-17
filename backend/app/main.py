from fastapi import FastAPI
from app.ingestion.github_loader import clone_repo
from app.ingestion.file_loader import load_code_files
from app.embeddings import embedder
from app.query.query_engine import search, generate_answer
from app.graph.graph_builder import build_graph

#frontend
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
print("MAIN FILE LOADED")

@app.on_event("startup")
def startup_load_index():
    # Try to load the most recently used repo index if it exists.
    loaded = embedder.load_latest_index()
    if loaded:
        print("Loaded persisted FAISS index on startup")
    else:
        print("No persisted FAISS index found on startup")

@app.post("/ingest")
def ingest_repo(repo_url: str):
    repo_name = repo_url.rstrip("/").split("/")[-1]
    path = clone_repo(repo_url, repo_name)
    
    return {"message": "Repo cloned", "path": path}


@app.post("/load")
def load(repo_url: str):
    repo_name = repo_url.rstrip("/").split("/")[-1]

    # ✅ ENSURE repo exists (this was missing)
    repo_path = clone_repo(repo_url, repo_name)

    print("Loading from path:", repo_path)

    files = load_code_files(repo_path)

    print("Total files found:", len(files))

    return {
        "total_files": len(files),
        "sample": files[:2]
    }

@app.post("/embed")
def embed(repo_url: str):
    global current_repo

    repo_name = repo_url.rstrip("/").split("/")[-1]
    repo_path = clone_repo(repo_url, repo_name)

    files = load_code_files(repo_path)

    repo_fingerprint = embedder.compute_repo_fingerprint(files)

    # ✅ Avoid re-embedding if the repo has not changed.
    if embedder.is_index_fresh(repo_name, repo_fingerprint):
        loaded = embedder.load_index(repo_name)
        if loaded:
            current_repo = repo_url
            return {
                "files_processed": len(files),
                "chunks_created": 0,
                "message": "Loaded existing index (no changes detected)."
            }

    # ✅ Rebuild index when repo changes.
    embedder.reset_index()
    total_chunks = 0

    for file in files:
        chunks = embedder.chunk_code(file["content"])
        for chunk in chunks:
            embedder.add_to_index(chunk, {"path": file["path"]})
            total_chunks += 1

    embedder.save_index(repo_name, repo_fingerprint)

    current_repo = repo_url  # ✅ store active repo

    return {
        "files_processed": len(files),
        "chunks_created": total_chunks
    }

@app.post("/search")
def search_code(query: str):
    results = search(query)

    return {
        "query": query,
        "results": results
    }

@app.post("/ask")
def ask(query: str):
    if embedder.index.ntotal == 0:
        return {
            "answer": "No repo embedded yet. Please run /embed first."
        }

    results = search(query)
    answer = generate_answer(query, results)

    return {
        "query": query,
        "answer": answer
    }

@app.get("/graph")
def get_graph(repo_url: str):
    repo_name = repo_url.rstrip("/").split("/")[-1]
    repo_path = clone_repo(repo_url, repo_name)

    files = load_code_files(repo_path)

    graph = build_graph(files)

    return {
        "nodes": len(files),
        "edges": len(graph),
        "graph": graph[:100]  # preview
    }
