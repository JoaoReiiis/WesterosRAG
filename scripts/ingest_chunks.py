import json
from pathlib import Path

import ollama
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct


chunk_source = Path("data/chunks_nlp")
qdrant = QdrantClient(url="http://localhost:6333")
collection = "story_chunks"
embedding_model = "bge-m3:567m"

payload_fields = [
    "text",
    "book_id",
    "book_title",
    "chapter_id",
    "chapter_index",
    "chapter_title",
    "pov_character",
    "chunk_index",
    "characters_explicit",
]

point_id = 0
for chunk_file in sorted(chunk_source.glob("*.jsonl")):
    with chunk_file.open(encoding="utf-8") as chunks:
        for line in chunks:
            chunk = json.loads(line)
            embedding = ollama.embed(
                model=embedding_model,
                input=chunk["text"],
            ).embeddings[0]

            qdrant.upsert(
                collection_name=collection,
                wait=True,
                points=[
                    PointStruct(
                        id=point_id,
                        vector=embedding,
                        payload={field: chunk.get(field) for field in payload_fields},
                    )
                ],
            )

            point_id += 1
qdrant.close()
