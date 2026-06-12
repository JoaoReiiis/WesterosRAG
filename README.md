# Westeros RAG

RAG local para busca semântica e síntese de respostas sobre os livros de
_As Crônicas de Gelo e Fogo_. O projeto usa Ollama para embeddings e geração,
Qdrant como banco vetorial e BM25 como baseline de busca por palavras-chave.

## Pré-requisitos

- Python 3.12 ou superior;
- [uv](https://docs.astral.sh/uv/);
- [Ollama](https://ollama.com/);
- Docker com Docker Compose.

Instale as dependências e baixe os modelos usados pelo projeto:

```bash
uv sync
ollama pull bge-m3:567m
ollama pull gemma4:e4b
```

## Pré-processamento

Caso tenha os livros em EPUB, coloque um EPUB em `data/livros/`, configure o caminho e o título no início de
`preprocess/extrair_capitulos.py` e execute o fluxo nesta ordem:

```bash
uv run python preprocess/baixar_personagens.py
uv run python preprocess/extrair_capitulos.py
uv run python preprocess/criar_chunks.py
uv run python preprocess/marcar_personagens.py
```

Do contrario basta apenas utilizar:

```bash
uv run python preprocess/baixar_personagens.py
#uv run python preprocess/extrair_capitulos.py
uv run python preprocess/criar_chunks.py
uv run python preprocess/marcar_personagens.py
```

O repositorio já conta os textos extraidos.

### Extração dos capítulos

Edite estas variáveis no início de `preprocess/extrair_capitulos.py`:

```python
CAMINHO_EPUB = Path("data/livros/caminho-do-livro.epub")
TITULO_LIVRO = "A Tormenta de Espadas"
```

Depois execute:

```bash
uv run python preprocess/extrair_capitulos.py
```

O script imprime os capítulos encontrados no sumário do EPUB e gera um arquivo
`data/chapters/<book_id>.jsonl`, com um capítulo por linha. Capa, ficha técnica
e apêndices não são extraídos.

O `book_id` é gerado automaticamente pelas iniciais do título. Por exemplo,
`A Tormenta de Espadas` gera `atde`.

### Criação dos chunks

Depois de separar os capítulos, execute:

```bash
uv run python preprocess/criar_chunks.py
```

Por padrão, o script lê todos os arquivos `data/chapters/*.jsonl` e grava os
chunks correspondentes em `data/chunks/`. Cada chunk:

- pertence a um único capítulo;
- é formado por frases completas, preservando as quebras de parágrafo;
- busca aproximadamente 400 palavras, dentro da faixa de 300–500;
- repete até 3 frases finais do chunk anterior, buscando 75 palavras de
  sobreposição e limitando-a a 100 palavras quando possível.

Os limites podem ser ajustados editando as constantes no início do script:

```bash
MINIMO_PALAVRAS = 300
ALVO_PALAVRAS = 400
MAXIMO_PALAVRAS = 500
ALVO_PALAVRAS_SOBREPOSICAO = 75
MAXIMO_PALAVRAS_SOBREPOSICAO = 100
MAXIMO_FRASES_SOBREPOSICAO = 3
```

Essas constantes ficam no início de `preprocess/criar_chunks.py`. Além do
texto, cada linha gerada inclui os metadados do livro e capítulo, intervalos de
parágrafos e frases, contagem de palavras e tamanho da sobreposição.

### Marcação de personagens

O arquivo `preprocess/personagens.json` contém os nomes dos personagens.
Para enriquecer os chunks com um `spaCy EntityRuler`, execute:

```bash
uv run python preprocess/marcar_personagens.py
```

O script lê `data/chunks/*.jsonl`, grava o resultado em
`data/chunks_nlp/*.jsonl` e adiciona `characters_explicit`, uma lista com os
nomes normalizados dos personagens mencionados.

O reconhecimento ignora diferenças entre maiúsculas e minúsculas. Nomes
repetidos são adicionados apenas uma vez ao `EntityRuler`.

Para baixar os personagens da API que possuem o campo `name` preenchido:

```bash
uv run python preprocess/baixar_personagens.py
```

A lista de nomes é gravada em `preprocess/personagens.json`.

## Banco vetorial

Inicie o Qdrant:

```bash
docker compose up -d
```

Crie a coleção `story_chunks` e seus índices de payload:

```bash
uv run python scripts/create_collection.py
```

Esse comando apaga e recria a coleção `story_chunks` caso ela já exista.

Gere os embeddings com `bge-m3:567m` e envie os chunks sequencialmente:

```bash
uv run python scripts/ingest_chunks.py
```

## Buscas

O diretório `demo/` possui três cenários vetoriais que demonstram as
funcionalidades centrais do Qdrant:

```bash
uv run python demo/01_busca_vetorial.py
uv run python demo/02_busca_vetorial_com_filtros.py
uv run python demo/03_busca_vetorial_agrupada.py
```

Os cenários cobrem busca semântica simples, combinação de filtros de payload e
agrupamento dos resultados. Cada execução grava os resultados em `resultados/`.

- `01_busca_vetorial.py`: similaridade semântica sem filtros;
- `02_busca_vetorial_com_filtros.py`: combina livro, intervalo de capítulos e
  personagem explicitamente mencionado;
- `03_busca_vetorial_agrupada.py`: retorna o trecho mais relevante de cada
  livro, evitando que um único livro domine a resposta.

### Busca tradicional com BM25

O BM25 funciona como baseline de busca por palavras-chave para comparação com
a busca vetorial. Ele lê diretamente os chunks em `data/chunks_nlp/` e usa a
implementação `BM25Okapi` da biblioteca `rank-bm25` para calcular a relevância,
sem utilizar embeddings ou o Qdrant:

```bash
uv run python demo/04_busca_bm25.py
```

O BM25 usa a mesma pergunta da busca vetorial simples, permitindo comparar os
trechos e a ordenação produzidos por cada abordagem. Os valores dos scores não
devem ser comparados diretamente, pois BM25 e similaridade cosseno usam escalas
diferentes.

## Fluxo completo

O `main.py` recebe uma pergunta, cria o plano de busca, consulta o Qdrant e usa
outro LLM para sintetizar os trechos encontrados. O query builder e o
sintetizador ficam isolados em `query_builder.py` e `sintetizador.py`:

```bash
uv run python main.py
```
