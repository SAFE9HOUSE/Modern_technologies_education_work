from agent_func import search_docs
q = "какой приоритет у задач по умолчанию?"
for k in (3, 5):
    r = search_docs(q, limit=k)
    print(f"k={k}: len={len(r)}, ~{len(r)//4} токенов")
    