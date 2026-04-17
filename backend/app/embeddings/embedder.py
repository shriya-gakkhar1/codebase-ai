from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import hashlib
import json
import os

is_index_built = False

# ✅ Load local embedding model (downloads once)
model = SentenceTransformer("all-MiniLM-L6-v2")

# ✅ Get embedding dimension automatically
dimension = model.get_sentence_embedding_dimension()

# ✅ Create FAISS index
index = faiss.IndexFlatL2(dimension)

# ✅ Store documents + metadata
documents = []

# ✅ Persistence base directory
BASE_INDEX_DIR = os.path.join("data", "faiss")

def _get_repo_index_dir(repo_name: str) -> str:
    return os.path.join(BASE_INDEX_DIR, repo_name)

def _get_manifest_path(repo_name: str) -> str:
    return os.path.join(_get_repo_index_dir(repo_name), "manifest.json")

def _get_index_path(repo_name: str) -> str:
    return os.path.join(_get_repo_index_dir(repo_name), "index.faiss")

def _get_documents_path(repo_name: str) -> str:
    return os.path.join(_get_repo_index_dir(repo_name), "documents.json")

def _get_last_repo_path() -> str:
    return os.path.join(BASE_INDEX_DIR, "last_repo.txt")

# 🔹 Chunking function
def chunk_code(text, chunk_size=500):
    chunks = []
    for i in range(0, len(text), chunk_size):
        chunks.append(text[i:i+chunk_size])
    return chunks

# 🔹 Generate embedding (LOCAL, FREE)
def get_embedding(text):
    return model.encode(text).tolist()

# 🔹 Create a stable fingerprint to detect repo changes
def compute_repo_fingerprint(files):
    # Hash path + size + mtime for each file to avoid re-embedding unchanged repos.
    hasher = hashlib.sha256()
    for file in sorted(files, key=lambda f: f["path"]):
        path = file["path"]
        try:
            stat = os.stat(path)
            hasher.update(path.encode("utf-8", errors="ignore"))
            hasher.update(str(stat.st_size).encode("utf-8"))
            hasher.update(str(int(stat.st_mtime)).encode("utf-8"))
        except FileNotFoundError:
            # If file disappears between scan and fingerprint, skip it.
            continue
    return hasher.hexdigest()

def reset_index():
    global index, documents, is_index_built
    index = faiss.IndexFlatL2(dimension)
    documents = []
    is_index_built = False

def save_index(repo_name: str, fingerprint: str):
    os.makedirs(_get_repo_index_dir(repo_name), exist_ok=True)

    # Persist FAISS and documents side-by-side.
    faiss.write_index(index, _get_index_path(repo_name))
    with open(_get_documents_path(repo_name), "w", encoding="utf-8") as f:
        json.dump(documents, f, ensure_ascii=True, indent=2)

    manifest = {
        "repo_name": repo_name,
        "fingerprint": fingerprint,
        "documents": len(documents)
    }
    with open(_get_manifest_path(repo_name), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=True, indent=2)

    with open(_get_last_repo_path(), "w", encoding="utf-8") as f:
        f.write(repo_name)

def load_index(repo_name: str) -> bool:
    global index, documents, is_index_built

    index_path = _get_index_path(repo_name)
    docs_path = _get_documents_path(repo_name)

    if not os.path.exists(index_path) or not os.path.exists(docs_path):
        return False

    index = faiss.read_index(index_path)
    with open(docs_path, "r", encoding="utf-8") as f:
        documents = json.load(f)

    is_index_built = True
    return True

def read_manifest(repo_name: str):
    manifest_path = _get_manifest_path(repo_name)
    if not os.path.exists(manifest_path):
        return None
    with open(manifest_path, "r", encoding="utf-8") as f:
        return json.load(f)

def is_index_fresh(repo_name: str, fingerprint: str) -> bool:
    manifest = read_manifest(repo_name)
    if not manifest:
        return False
    return manifest.get("fingerprint") == fingerprint

def load_latest_index() -> bool:
    last_repo_path = _get_last_repo_path()
    if not os.path.exists(last_repo_path):
        return False
    with open(last_repo_path, "r", encoding="utf-8") as f:
        repo_name = f.read().strip()
    if not repo_name:
        return False
    return load_index(repo_name)

# 🔹 Add to FAISS index
def add_to_index(text, metadata):
    global is_index_built

    vector = get_embedding(text)

    index.add(np.array([vector]).astype("float32"))

    documents.append({
        "text": text,
        "meta": metadata
    })

    is_index_built = True