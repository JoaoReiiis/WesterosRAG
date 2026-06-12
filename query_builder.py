import json
from pathlib import Path

import ollama


modelo = "gemma4:e4b"

livros = ["agdt", "afdr", "atde", "ofdc", "addd"]
povs = [
    "aeron_greyjoy",
    "areo_hotah",
    "arianne_martell",
    "arya_stark",
    "arys_oakheart",
    "asha_greyjoy",
    "barristan_selmy",
    "bran_stark",
    "brienne_tarth",
    "catelyn_stark",
    "cersei_lannister",
    "daenerys_targaryen",
    "davos_seaworth",
    "eddard_stark",
    "jaime_lannister",
    "jon_connington",
    "jon_snow",
    "melisandre",
    "quentyn_martell",
    "samwell_tarly",
    "sansa_stark",
    "theon_greyjoy",
    "tyrion_lannister",
    "victarion_greyjoy",
]

personagens = set()
for caminho in Path("data/chunks_nlp").glob("*.jsonl"):
    for linha in caminho.open(encoding="utf-8"):
        personagens.update(json.loads(linha)["characters_explicit"])
personagens = sorted(personagens)

schema = {
    "type": "object",
    "additionalProperties": False,
    "required": ["filters", "group_by", "limit"],
    "properties": {
        "filters": {
            "type": "object",
            "additionalProperties": False,
            "required": [
                "book_id",
                "chapter_min",
                "chapter_max",
                "pov_character",
                "characters_explicit",
            ],
            "properties": {
                "book_id": {
                    "type": ["string", "null"],
                    "enum": [*livros, None],
                },
                "chapter_min": {
                    "type": ["integer", "null"],
                    "enum": [None, *range(1, 83)],
                },
                "chapter_max": {
                    "type": ["integer", "null"],
                    "enum": [None, *range(1, 83)],
                },
                "pov_character": {
                    "type": ["string", "null"],
                    "enum": [*povs, None],
                },
                "characters_explicit": {
                    "type": "array",
                    "items": {"type": "string", "enum": personagens},
                },
            },
        },
        "group_by": {
            "type": ["string", "null"],
            "enum": ["book_id", "chapter_id", "pov_character", None],
            "description": "Campo usado para garantir resultados de livros, capítulos ou POVs diferentes.",
        },
        "limit": {"type": "integer", "enum": [3, 5, 10]},
    },
}

prompt = """Transforme a pergunta em um plano de busca semântica.

Livros disponíveis:
- agdt: A Guerra dos Tronos
- afdr: A Fúria dos Reis
- atde: A Tormenta de Espadas
- ofdc: O Festim dos Corvos
- addd: A Dança dos Dragões

Use filtros somente quando a pergunta pedir explicitamente um livro, intervalo
de capítulos, POV ou personagem. Nunca invente filtros. Nomes de personagens
devem usar snake_case.

- Preencha characters_explicit somente quando a pergunta mencionar
  explicitamente um ou mais personagens.
- Palavras ou frases pedidas para busca nunca são filtros de personagem.
- Use group_by somente quando a pergunta pedir comparação ou resultados
  diferentes por livro, capítulo ou POV.
- Quando não houver agrupamento, use group_by null.
- Agrupamento sem restrições explícitas deve ter todos os filtros vazios.
- pedir vários trechos não significa agrupamento

Regras de agrupamento:
- "em capítulos diferentes", "capítulos distintos" ou "um por capítulo":
  group_by chapter_id
- "em livros diferentes", "compare por livro" ou "um por livro":
  group_by book_id
- "diferentes POVs", "compare por POV" ou "um por POV":
  group_by pov_character
"""

def criar_plano(pergunta):
    resposta = ollama.chat(
        model=modelo,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": pergunta},
        ],
        format=schema,
        options={"temperature": 0},
    )
    return json.loads(resposta.message.content)
