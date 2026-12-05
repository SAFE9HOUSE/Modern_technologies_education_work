from agent_func import keyword_search_docs, search_docs

QUESTIONS = [
    # 1-4: синонимы/перефразы
    {"q": "на чём написан проект?", "file": "README.MD"},
    {"q": "какой минимальный перечень функционала?", "file": "TO_DO.MD"},  
    {"q": "какие задачи наиболее приоритетны", "file": "PRIOT.MD"},
    {"q": "как устроен слой хранения данных?", "file": "ARCH.md"},
    # 5-10: обычные вопросы
    {"q": "какой план по реализации проекта?", "file": "PLAN.MD"},
    {"q": "какие технологии используются?", "file": "README.MD"},
    {"q": "как добавить упражнение в тренировку?", "file": "TO_DO.MD"},
    {"q": "как удалить день тренировки?", "file": "FIRSTLY.md"},
    {"q": "как экспортировать данные о прогрессе?", "file": "NEW.md"},
    {"q": "какие фичи предлагаются для улучшения?", "file": "NEW.md"},
]


def get_files(result: str) -> set:
    """Достаёт имена файлов из результата поиска (оба формата)."""
    files = set()
    for line in result.split("\n"):
        if line.startswith("[") and "]" in line:
            inner = line[1:].split("]")[0]
            fname = inner.split("§")[0].strip()
            files.add(fname)
    return files


def hit_at_k(search_fn, k: int) -> float:
    hits = 0
    for item in QUESTIONS:
        result = search_fn(item["q"], limit=k)
        files = get_files(result)
        if item["file"] in files:
            hits += 1
    return hits / len(QUESTIONS)


if __name__ == "__main__":
    print(f"Вопросов: {len(QUESTIONS)}\n")

    for name, fn in [("keyword", keyword_search_docs), ("vector", search_docs)]:
        h1 = hit_at_k(fn, 1)
        h3 = hit_at_k(fn, 3)
        print(f"{name}: hit@1={h1:.2f}, hit@3={h3:.2f}")

    print("\n=== Детально по вопросам (top-3) ===")
    for i, item in enumerate(QUESTIONS, 1):
        print(f"\n{i}. {item['q']} (ответ: {item['file']})")
        for name, fn in [("keyword", keyword_search_docs), ("vector", search_docs)]:
            files = get_files(fn(item["q"], limit=3))
            mark = "+" if item["file"] in files else "-"
            print(f"   {name}: {mark} {sorted(files)[:3]}")