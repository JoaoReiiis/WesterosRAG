from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PayloadSchemaType, VectorParams


qdrant = QdrantClient(url="http://localhost:6333")
collection = "story_chunks"
vector_size = 1024

filter_indexes = {
    "text": PayloadSchemaType.TEXT,
    "book_id": PayloadSchemaType.KEYWORD,
    "book_title": PayloadSchemaType.KEYWORD,
    "chapter_id": PayloadSchemaType.KEYWORD,
    "chapter_index": PayloadSchemaType.INTEGER,
    "chapter_title": PayloadSchemaType.KEYWORD,
    "pov_character": PayloadSchemaType.KEYWORD,
    "chunk_index": PayloadSchemaType.INTEGER,
    "characters_explicit": PayloadSchemaType.KEYWORD,
}

def criar_indices_payload():
    for field, schema in filter_indexes.items():
        qdrant.create_payload_index(
            collection_name=collection,
            field_name=field,
            field_schema=schema,
        )


if qdrant.collection_exists(collection):
    qdrant.delete_collection(collection)

qdrant.create_collection(
    collection_name=collection,
    vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
)

criar_indices_payload()

qdrant.close()
