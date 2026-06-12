import json
import ollama

modelo = "gemma4:e4b"

schema = {
    "type": "object",
    "additionalProperties": False,
    "required": ["resposta"],
    "properties": {"resposta": {"type": "string"}},
}

prompt = """Você é a etapa final de um sistema RAG.
Responda diretamente à pergunta usando somente os trechos fornecidos.
Cite as evidências como [Trecho N - Livro, Capítulo].
Não faça uma análise genérica e não explique seu raciocínio.
Não mencione personagens ou acontecimentos ausentes dos trechos.
Responda em no máximo três parágrafos.
Se os trechos não forem suficientes, diga isso."""


def sintetizar(pergunta, trechos):
    contexto = []
    for indice, trecho in enumerate(trechos, 1):
        contexto.append(
            f"""TRECHO {indice}
Livro: {trecho["livro"]}
Capítulo: {trecho["capitulo"]}
POV: {trecho["pov"]}
Texto:
{trecho["texto"]}"""
        )

    resposta = ollama.chat(
        model=modelo,
        messages=[
            {"role": "system", "content": prompt},
            {
                "role": "user",
                "content": (
                    "<contexto>\n"
                    + "\n\n".join(contexto)
                    + f"\n</contexto>\n\nPergunta final: {pergunta}"
                ),
            },
        ],
        format=schema,
        options={"temperature": 0},
        think=False,
    )
    return json.loads(resposta.message.content)["resposta"]
