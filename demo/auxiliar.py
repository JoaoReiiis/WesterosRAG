import ollama
from qdrant_client import QdrantClient

from relatorio import exibir_grupos, exibir_resultados


collection = "story_chunks"
embedding_model = "bge-m3:567m"
qdrant = QdrantClient(url="http://localhost:6333")


def criar_vetor(pergunta):
    return ollama.embed(model=embedding_model, input=pergunta).embeddings[0]
