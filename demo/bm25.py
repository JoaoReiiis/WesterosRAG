import json
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from rank_bm25 import BM25Okapi


REGEX_PALAVRA = re.compile(r"\b[\w]+(?:[-'’][\w]+)*\b")


def tokenizar(texto):
    texto = unicodedata.normalize("NFKD", texto.casefold())
    texto = texto.encode("ascii", "ignore").decode()
    return REGEX_PALAVRA.findall(texto)


@dataclass
class ResultadoBM25:
    payload: dict
    score: float


class BM25:
    def __init__(self, documentos, k1=1.5, b=0.75):
        self.documentos = documentos
        self.indice = (
            BM25Okapi(
                [tokenizar(documento["text"]) for documento in documentos],
                k1=k1,
                b=b,
            )
            if documentos
            else None
        )

    @classmethod
    def carregar_chunks(cls, diretorio=Path("data/chunks_nlp")):
        documentos = []
        for caminho in sorted(diretorio.glob("*.jsonl")):
            with caminho.open(encoding="utf-8") as arquivo:
                documentos.extend(json.loads(linha) for linha in arquivo)
        return cls(documentos)

    def buscar(self, pergunta, limit=5):
        if self.indice is None:
            return []

        scores = self.indice.get_scores(tokenizar(pergunta))
        melhores = sorted(
            enumerate(scores),
            key=lambda item: item[1],
            reverse=True,
        )[:limit]
        return [
            ResultadoBM25(payload=self.documentos[id_documento], score=float(score))
            for id_documento, score in melhores
            if score > 0
        ]
