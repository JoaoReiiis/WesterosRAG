from auxiliar import collection, criar_vetor, exibir_grupos, qdrant


pergunta = "Como a instabilidade política aparece de formas diferentes nos livros da base?"
vetor = criar_vetor(pergunta)

grupos = qdrant.query_points_groups(
    collection_name=collection,
    query=vetor,
    group_by="book_id",
    group_size=1,
    limit=5,
    with_vectors=False,
).groups

exibir_grupos("03 BUSCA VETORIAL AGRUPADA POR LIVRO", grupos, pergunta)

qdrant.close()
