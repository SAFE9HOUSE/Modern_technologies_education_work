from agent_func import search_docs, keyword_search_docs

if __name__ == "__main__":
    print("=== 1) Синоним/перефраз ===")
    for q in ["Какие технологии используются?", "На чем написан проект?"]:
        print(f"\nЗапрос: {q}")
        print(search_docs(q, limit=2))

    print("\n=== 2) Не по теме ===")
    for q in ["Кошки бывают фиолетовыми?", "Лучшие спортсмены 21 века"]:
        print(f"\nЗапрос: {q}")
        print(search_docs(q, limit=2))

    print("\n=== 3) keyword vs vector ===")
    q = "Можно ли создать абсолютно любую тренировку?"
    print(f"\nЗапрос: {q}")
    print("--- keyword ---")
    print(keyword_search_docs(q, limit=2)[:300])
    print("--- vector ---")
    print(search_docs(q, limit=2)[:300])