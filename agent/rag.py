import numpy as np
from openai import OpenAI
from pathlib import Path
import re
import hashlib
import json
import time

INDEX_DIR = Path(__file__).parent / "index"
INDEX_DIR.mkdir(exist_ok=True)
INDEX_PATH = INDEX_DIR / "docs_index.json"

DOCS_DIR = Path(__file__).parent / "workspace" / "docs"

embed_client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",   
)
EMBED_MODEL = "bge-m3"   

def embed(texts: list[str]) -> list[list[float]]:
    response = embed_client.embeddings.create(model=EMBED_MODEL, input=texts)
    # сортируем по index, чтобы порядок совпадал с input
    ordered = sorted(response.data, key=lambda d: d.index)
    return [d.embedding for d in ordered]

def cosine(a, b) -> float:
    a = np.asarray(a, dtype=np.float32)
    b = np.asarray(b, dtype=np.float32)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

def chunk_markdown(path: Path, size: int = 800, overlap: int = 150) -> list[dict]:
    """Режет markdown по заголовкам, длинные секции — окнами с перекрытием."""
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")

    # Разбиваем на секции по заголовкам #, ##, ###
    sections = []
    current_title = ""
    current_lines = []
    for line in lines:
        m = re.match(r"^(#{1,3})\s+(.+)$", line)
        if m:
            if current_lines:
                sections.append((current_title, "\n".join(current_lines).strip()))
            current_title = line.strip()
            current_lines = []
        else:
            current_lines.append(line)
    if current_lines:
        sections.append((current_title, "\n".join(current_lines).strip()))

    chunks = []
    for title, body in sections:
        if not body:
            continue  # раздел только с заголовком — пропускаем
        if len(body) <= size:
            chunks.append({"file": path.name, "title": title, "text": body})
        else:
            start = 0
            while start < len(body):
                end = min(start + size, len(body))
                chunk_text = body[start:end]
                chunks.append({"file": path.name, "title": title, "text": chunk_text})
                if end == len(body):
                    break
                start = end - overlap
    return chunks

def _corpus_hash(size: int, overlap: int) -> str:
    """sha256 от модели, size/overlap и содержимого всех .md в docs/."""
    h = hashlib.sha256()
    h.update(f"{EMBED_MODEL}|{size}|{overlap}".encode())
    for p in sorted(DOCS_DIR.glob("*.md")):
        h.update(p.name.encode())
        h.update(p.read_bytes())
    return h.hexdigest()

def load_or_build_index(size: int = 800, overlap: int = 150) -> dict:
    """Загружает индекс с диска, если хэш совпал; иначе пересчитывает."""
    current_hash = _corpus_hash(size, overlap)

    # 1) пробуем загрузить кэш
    if INDEX_PATH.exists():
        try:
            data = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
            if data.get("hash") == current_hash and data.get("model") == EMBED_MODEL:
                print(f"INDEX: cache hit, {len(data['chunks'])} chunks")
                return data
        except Exception:
            pass  # битый индекс — пересоберём

    # 2) пересборка
    t0 = time.time()
    chunks = []
    for p in sorted(DOCS_DIR.glob("*.md")):
        chunks.extend(chunk_markdown(p, size, overlap))

    if not chunks:
        print("INDEX: rebuilt, 0 chunks (docs пуста)")
        data = {"hash": current_hash, "model": EMBED_MODEL,
                "size": size, "overlap": overlap, "chunks": []}
        INDEX_PATH.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return data

    # 3) эмбеддинги пачкой (один запрос)
    texts = [c["text"] for c in chunks]
    vectors = embed(texts)
    for c, v in zip(chunks, vectors):
        c["vector"] = v

    data = {
        "hash": current_hash,
        "model": EMBED_MODEL,
        "size": size,
        "overlap": overlap,
        "chunks": chunks,
    }
    INDEX_PATH.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    elapsed = time.time() - t0
    print(f"INDEX: rebuilt, {len(chunks)} chunks, {elapsed:.2f}s")
    return data