from auxiliar import collection, criar_vetor, exibir_resultados, qdrant


pergunta = "Em quais momentos a narrativa mostra personagens usando medo, punição ou intimidação como forma de manter poder?"
vetor = criar_vetor(pergunta)

resultados = qdrant.query_points(
    collection_name=collection,
    query=vetor,
    limit=5,
    with_vectors=False,
).points

exibir_resultados("01 BUSCA VETORIAL", resultados, pergunta)

qdrant.close()
