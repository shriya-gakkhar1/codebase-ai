import numpy as np
from app.embeddings import embedder

def search(query, k=5):
    query_vector = embedder.get_embedding(query)

    D, I = embedder.index.search(np.array([query_vector]).astype("float32"), k)

    results = []

    for idx in I[0]:
        # ✅ FIX: check valid index
        if 0 <= idx < len(embedder.documents):
            results.append(embedder.documents[idx])

    return results

def generate_answer(query, results):
    if not results:
        return "No relevant code found for your query."

    grouped = {}

    # 🔹 Group by file
    for r in results:
        path = r["meta"]["path"]
        if path not in grouped:
            grouped[path] = []
        grouped[path].append(r["text"])

    answer = f"🔍 Query: {query}\n\n"
    answer += "📁 Key Files:\n\n"

    explanations = []

    for i, (file, snippets) in enumerate(grouped.items(), 1):
        clean_path = file.split("Minor-Project\\")[-1]

        # Take only first meaningful chunk per file
        snippet = snippets[0]

# Clean formatting
        snippet = snippet.strip()

# Limit but keep readable block
        snippet = "\n".join(snippet.split("\n")[:15])

        answer += f"{i}. {clean_path}\n"
        answer += f"   → {snippet}...\n\n"

        explanations.append(clean_path)

    # 🔹 Smarter explanation
    answer += "🧠 Explanation:\n"
    answer += (
        f"The '{query}' functionality is spread across multiple files. "
        f"Key logic is present in {', '.join(explanations)}. "
        "These files handle user input, authentication services, and routing logic. "
        "Together, they implement the complete flow including validation, API calls, and access control."
    )

    return answer