from qdrant_client.models import FieldCondition, Filter, MatchValue, Range

from auxiliar import collection, criar_vetor, exibir_resultados, qdrant


pergunta = "Nos capítulos finais de A Dança dos Dragões, quando Jon Snow aparece, quais trechos mostram decisões difíceis sobre liderança e dever?"
vetor = criar_vetor(pergunta)

resultados = qdrant.query_points(
    collection_name=collection,
    query=vetor,
    query_filter=Filter(
        must=[
            FieldCondition(key="book_id", match=MatchValue(value="addd")),
            FieldCondition(key="chapter_index", range=Range(gte=60, lte=73)),
            FieldCondition(
                key="characters_explicit",
                match=MatchValue(value="jon_snow"),
            ),
        ]
    ),
    limit=5,
    with_vectors=False,
).points

exibir_resultados("02 BUSCA VETORIAL COM FILTROS", resultados, pergunta)

qdrant.close()
