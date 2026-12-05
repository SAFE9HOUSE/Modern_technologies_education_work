from rag import embed, cosine

if __name__ == "__main__":
    pairs = [
        ("удалить аккаунт", "стереть профиль"),
        ("создать тренировку", "добавить день тренировки"),
        ("жим лёжа с весом", "жим лёжа с собственным весом"),
        ("история тренировок", "история изменения веса"),
        ("удалить аккаунт", "погода в Москве"),
        ("прогресс в приседаниях", "рецепт борща"),
    ]
    texts = [t for pair in pairs for t in pair]
    vectors = embed(texts)
    print(f"Размерность вектора: {len(vectors[0])}")
    for i, (a, b) in enumerate(pairs):
        cos = cosine(vectors[2*i], vectors[2*i+1])
        print(f"{i+1}. '{a}' / '{b}' -> cos={cos:.3f}")