from rag import load_or_build_index
from pathlib import Path
import time

DOCS_DIR = Path(__file__).parent / "workspace" / "docs"

if __name__ == "__main__":
    print("=== Запуск 1: первый раз ===")
    t0 = time.time()
    idx = load_or_build_index(800, 150)
    print(f"время: {time.time()-t0:.2f}s, chunks={len(idx['chunks'])}")

    """
    print("\n=== Запуск 2: без изменений ===")
    t0 = time.time()
    idx = load_or_build_index(800, 150)
    print(f"время: {time.time()-t0:.2f}s, chunks={len(idx['chunks'])}")
    """

    """
    print("\n=== Запуск 3: меняем size (800 -> 400) ===")
    t0 = time.time()
    idx = load_or_build_index(400, 80)
    print(f"время: {time.time()-t0:.2f}s, chunks={len(idx['chunks'])}")
    """