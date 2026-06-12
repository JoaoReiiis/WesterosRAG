import json
import re
import unicodedata
from pathlib import Path

import spacy


DIRETORIO_CHUNKS = Path("data/chunks")
DIRETORIO_SAIDA = Path("data/chunks_nlp")
ARQUIVO_PERSONAGENS = Path("preprocess/personagens.json")


def criar_slug(texto):
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", texto.lower()).strip("_")


def criar_marcador():
    nomes = json.loads(ARQUIVO_PERSONAGENS.read_text(encoding="utf-8"))
    marcador = spacy.blank("pt")
    regras = marcador.add_pipe(
        "entity_ruler",
        config={"phrase_matcher_attr": "LOWER", "validate": True},
    )

    nomes_unicos = {}
    for nome in nomes:
        nomes_unicos.setdefault(nome.casefold(), nome)

    regras.add_patterns(
        [
            {"label": "CHARACTER", "pattern": nome, "id": criar_slug(nome)}
            for nome in nomes_unicos.values()
        ]
    )
    return marcador


def marcar_arquivo(marcador, arquivo_entrada, arquivo_saida):
    quantidade = 0

    with arquivo_entrada.open(encoding="utf-8") as entrada, arquivo_saida.open(
        "w", encoding="utf-8"
    ) as saida:
        for linha in entrada:
            chunk = json.loads(linha)
            entidades = marcador(chunk["text"]).ents
            chunk["characters_explicit"] = list(
                dict.fromkeys(entidade.ent_id_ for entidade in entidades)
            )
            saida.write(json.dumps(chunk, ensure_ascii=False) + "\n")
            quantidade += 1

    return quantidade


def main():
    DIRETORIO_SAIDA.mkdir(parents=True, exist_ok=True)
    marcador = criar_marcador()
    total = 0

    for arquivo_entrada in sorted(DIRETORIO_CHUNKS.glob("*.jsonl")):
        arquivo_saida = DIRETORIO_SAIDA / arquivo_entrada.name
        quantidade = marcar_arquivo(marcador, arquivo_entrada, arquivo_saida)
        total += quantidade
        print(f"{arquivo_entrada} -> {arquivo_saida}: {quantidade} chunks")

    print(f"\nTotal: {total} chunks enriquecidos.")


if __name__ == "__main__":
    main()
