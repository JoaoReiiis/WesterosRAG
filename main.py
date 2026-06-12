import json

import ollama
from qdrant_client import QdrantClient
from qdrant_client.models import FieldCondition, Filter, MatchAny, MatchValue, Range

from query_builder import criar_plano
from sintetizador import sintetizar


modelo_embedding = "bge-m3:567m"
colecao = "story_chunks"
qdrant = QdrantClient(url="http://localhost:6333")


def criar_filtro(filtros):
    condicoes = []

    if filtros["book_id"]:
        condicoes.append(
            FieldCondition(key="book_id", match=MatchValue(value=filtros["book_id"]))
        )

    if filtros["chapter_min"] or filtros["chapter_max"]:
        condicoes.append(
            FieldCondition(
                key="chapter_index",
                range=Range(
                    gte=filtros["chapter_min"],
                    lte=filtros["chapter_max"],
                ),
            )
        )

    if filtros["pov_character"]:
        condicoes.append(
            FieldCondition(
                key="pov_character",
                match=MatchValue(value=filtros["pov_character"]),
            )
        )

    if filtros["characters_explicit"]:
        condicoes.append(
            FieldCondition(
                key="characters_explicit",
                match=MatchAny(any=filtros["characters_explicit"]),
            )
        )

    return Filter(must=condicoes) if condicoes else None


pergunta = input("Pergunta: ").strip()
if not pergunta:
    raise SystemExit("A pergunta não pode ser vazia.")

plano = criar_plano(pergunta)
print("\nPlano de busca:")
print(json.dumps(plano, ensure_ascii=False, indent=2))

vetor = ollama.embed(model=modelo_embedding, input=pergunta).embeddings[0]
filtro = criar_filtro(plano["filters"])

if plano["group_by"]:
    grupos = qdrant.query_points_groups(
        collection_name=colecao,
        query=vetor,
        query_filter=filtro,
        group_by=plano["group_by"],
        group_size=1,
        limit=plano["limit"],
        with_vectors=False,
    ).groups
    resultados = [grupo.hits[0] for grupo in grupos]
else:
    resultados = qdrant.query_points(
        collection_name=colecao,
        query=vetor,
        query_filter=filtro,
        limit=plano["limit"],
        with_vectors=False,
    ).points

trechos = []
for resultado in resultados[:5]:
    payload = resultado.payload
    trechos.append(
        {
            "livro": payload["book_title"],
            "capitulo": f'{payload["chapter_title"]} ({payload["chapter_index"]})',
            "pov": payload["pov_character"],
            "texto": payload["text"],
        }
    )

print("\nResposta:")
print(sintetizar(pergunta, trechos))

qdrant.close()
