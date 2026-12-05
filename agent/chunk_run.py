from rag import chunk_markdown
from pathlib import Path

if __name__ == "__main__":
    DOCS_DIR = Path(__file__).parent / "workspace" / "docs"

    # 1) Число фрагментов по каждому файлу
    total = 0
    all_chunks = []
    for p in sorted(DOCS_DIR.glob("*.md")):
        chunks = chunk_markdown(p, size=800, overlap=150)
        print(f"{p.name}: {len(chunks)} фрагментов")
        total += len(chunks)
        all_chunks.extend(chunks)
    print(f"Всего: {total}")

    # 2) Показать фрагменты из всех файлов
    print("\n=== Примеры фрагментов ===")
    for c in all_chunks[:5]:
        print("---")
        print(c["file"], "§", c["title"])
        print(c["text"][:200])
        print(f"(длина: {len(c['text'])} символов)")

    # 3) Проверка: ни один фрагмент не длиннее size
    print("\n=== Длины фрагментов ===")
    too_long = [c for c in all_chunks if len(c["text"]) > 800]
    print(f"Всего фрагментов: {len(all_chunks)}")
    print(f"Длиннее 800: {len(too_long)}")   

    # 4) Проверка перекрытия на длинной секции (ищем по всем файлам)
    print("\n=== Перекрытие ===")
    found = False
    for p in sorted(DOCS_DIR.glob("*.md")):
        chunks = chunk_markdown(p, 800, 150)
        for i in range(len(chunks) - 1):
            a, b = chunks[i], chunks[i + 1]
            if a["title"] == b["title"]:
                tail = a["text"][-150:]
                ok = tail[:50] in b["text"]
                print(f"{p.name} § {a['title']}: overlap={'OK' if ok else 'НЕТ'}")
                found = True
    if not found:
        print("Длинных секций с окнами не найдено (все секции короче 800)")