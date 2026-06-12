from pathlib import Path


def _formatar_payload(payload):
    pov = str(payload.get("pov_character") or "").replace("_", " ").title()
    pov = pov or "Não informado"
    personagens = ", ".join(
        f"`{str(personagem).replace('_', ' ').title()}`"
        for personagem in payload.get("characters_explicit") or []
    ) or "Nenhum personagem identificado"
    trecho = "\n".join(
        f"> {linha}" if linha else ">" for linha in payload["text"].splitlines()
    )
    return pov, personagens, trecho


def _salvar(titulo, pergunta, resumo, secoes, quantidade, rotulo_quantidade):
    nome = "".join(
        caractere.lower() if caractere.isalnum() else "-" for caractere in titulo
    )
    nome = "-".join(parte for parte in nome.split("-") if parte)
    caminho = Path("resultados") / f"{nome}.md"
    caminho.parent.mkdir(parents=True, exist_ok=True)

    pergunta = "\n".join(f"> {linha}" for linha in pergunta.splitlines())
    markdown = f"""# {titulo}

> **Pergunta de pesquisa:**
>
{pergunta}

## Visão geral

**{rotulo_quantidade}:** {quantidade}

{resumo}

---

{secoes}
"""
    caminho.write_text(markdown.rstrip() + "\n", encoding="utf-8")


def exibir_resultados(titulo, resultados, pergunta):
    resultados = list(resultados)
    resumo = [
        "| # | Livro | Capítulo | POV | Relevância |",
        "| ---: | --- | --- | --- | ---: |",
    ]
    secoes = []

    for posicao, resultado in enumerate(resultados, 1):
        payload = resultado.payload
        score = f"{resultado.score:.4f}"
        pov, personagens, trecho = _formatar_payload(payload)
        livro = str(payload["book_title"]).replace("|", r"\|").replace("\n", " ")
        capitulo = str(payload["chapter_title"]).replace("|", r"\|").replace("\n", " ")
        pov_tabela = pov.replace("|", r"\|").replace("\n", " ")

        resumo.append(f"| {posicao} | {livro} | {capitulo} | {pov_tabela} | {score} |")
        secoes.append(
            f"""## {posicao:02d}. {payload['book_title']} · {payload['chapter_title']}

> **Relevância:** {score}  
> **Ponto de vista:** {pov}  
> **Localização:** capítulo {payload['chapter_index']} · chunk {payload['chunk_index']} · livro `{payload['book_id']}`  
> **Personagens identificados:** {personagens}

### Trecho

{trecho}

---"""
        )

    _salvar(
        titulo,
        pergunta,
        "\n".join(resumo),
        "\n\n".join(secoes),
        len(resultados),
        "Resultados encontrados",
    )


def exibir_grupos(titulo, grupos, pergunta):
    grupos = list(grupos)
    resumo = [
        "| # | Grupo | Livro | Capítulo | Relevância |",
        "| ---: | --- | --- | --- | ---: |",
    ]
    secoes = []

    for posicao, grupo in enumerate(grupos, 1):
        resultado = grupo.hits[0]
        payload = resultado.payload
        score = f"{resultado.score:.4f}"
        pov, personagens, trecho = _formatar_payload(payload)
        grupo_formatado = str(grupo.id or "").replace("_", " ").title()
        grupo_formatado = grupo_formatado or "Não informado"
        grupo_tabela = grupo_formatado.replace("|", r"\|").replace("\n", " ")
        livro = str(payload["book_title"]).replace("|", r"\|").replace("\n", " ")
        capitulo = str(payload["chapter_title"]).replace("|", r"\|").replace("\n", " ")

        resumo.append(f"| {posicao} | {grupo_tabela} | {livro} | {capitulo} | {score} |")
        secoes.append(
            f"""## {posicao:02d}. Grupo: {grupo_formatado}

> **Relevância:** {score}  
> **Livro e capítulo:** {payload['book_title']} · {payload['chapter_title']}  
> **Ponto de vista:** {pov}  
> **Localização:** capítulo {payload['chapter_index']} · chunk {payload['chunk_index']} · grupo `{grupo.id}`  
> **Personagens identificados:** {personagens}

### Trecho mais relevante do grupo

{trecho}

---"""
        )

    _salvar(
        titulo,
        pergunta,
        "\n".join(resumo),
        "\n\n".join(secoes),
        len(grupos),
        "Grupos encontrados",
    )
