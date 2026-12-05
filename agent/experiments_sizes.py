from rag import load_or_build_index, embed, cosine
from key_vs_vec import QUESTIONS

def search_with_size(query, size, overlap, limit=3):
    index = load_or_build_index(size, overlap)
    q_vec = embed([query])[0]
    scored = [(cosine(q_vec, c["vector"]), c) for c in index["chunks"]]
    scored.sort(key=lambda x: -x[0])
    top = scored[:limit]
    return {c["file"] for _, c in top}

def hit_at_k_size(size, overlap, k):
    hits = 0
    for item in QUESTIONS:
        files = search_with_size(item["q"], size, overlap, limit=k)
        if item["file"] in files:
            hits += 1
    return hits / len(QUESTIONS)

if __name__ == "__main__":
    for size, overlap in [(300, 60), (800, 150), (1500, 280)]:
        print(f"\n=== size={size}, overlap={overlap} ===")
        idx = load_or_build_index(size, overlap)
        print(f"chunks={len(idx['chunks'])}")
        h1 = hit_at_k_size(size, overlap, 1)
        h3 = hit_at_k_size(size, overlap, 3)
        print(f"vector hit@1={h1:.2f}, hit@3={h3:.2f}")