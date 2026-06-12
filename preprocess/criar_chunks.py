import json
import re
from pathlib import Path


DIRETORIO_CAPITULOS = Path("data/chapters")
DIRETORIO_CHUNKS = Path("data/chunks")

MINIMO_PALAVRAS = 300
ALVO_PALAVRAS = 400
MAXIMO_PALAVRAS = 500
ALVO_PALAVRAS_SOBREPOSICAO = 75
MAXIMO_PALAVRAS_SOBREPOSICAO = 100
MAXIMO_FRASES_SOBREPOSICAO = 3

REGEX_PALAVRA = re.compile(r"\b[\w]+(?:[-'’][\w]+)*\b")
REGEX_SEPARAR_FRASES = re.compile(r"(?<=[.!?…])\s+")
REGEX_ABREVIACAO = re.compile(
    r"\b(?:D|Dr|Dra|Ex|P|Prof|Profa|S|Sr|Sra|Srta|St)\.", re.IGNORECASE
)
MARCADOR_PONTO = "<PONTO>"


def contar_palavras(texto):
    return len(REGEX_PALAVRA.findall(texto))


def separar_frases(texto):
    frases = []

    for indice_paragrafo, paragrafo in enumerate(
        re.split(r"\n\s*\n+", texto.strip()), start=1
    ):
        paragrafo = re.sub(r"\s+", " ", paragrafo).strip()
        if not paragrafo:
            continue

        texto_protegido = REGEX_ABREVIACAO.sub(
            lambda resultado: resultado.group().replace(".", MARCADOR_PONTO),
            paragrafo,
        )
        for frase in REGEX_SEPARAR_FRASES.split(texto_protegido):
            frase = frase.replace(MARCADOR_PONTO, ".").strip()
            if frase:
                frases.append((frase, indice_paragrafo, contar_palavras(frase)))

    return frases


def calcular_inicios_sobreposicao(frases):
    inicios = {}

    for fim in range(1, len(frases) + 1):
        inicio = fim
        palavras = 0

        for indice in range(fim - 1, max(-1, fim - MAXIMO_FRASES_SOBREPOSICAO - 1), -1):
            palavras_frase = frases[indice][2]
            if palavras and palavras + palavras_frase > MAXIMO_PALAVRAS_SOBREPOSICAO:
                break

            inicio = indice
            palavras += palavras_frase
            if palavras >= ALVO_PALAVRAS_SOBREPOSICAO:
                break

        inicios[fim] = inicio

    return inicios


def escolher_intervalos(frases):
    prefixo_palavras = [0]
    for _, _, quantidade in frases:
        prefixo_palavras.append(prefixo_palavras[-1] + quantidade)

    inicios_sobreposicao = calcular_inicios_sobreposicao(frases)
    melhores = {0: (0, None, None)}

    for fim_anterior in range(len(frases)):
        if fim_anterior not in melhores:
            continue

        inicio = 0 if fim_anterior == 0 else inicios_sobreposicao[fim_anterior]
        if prefixo_palavras[fim_anterior + 1] - prefixo_palavras[inicio] > MAXIMO_PALAVRAS:
            inicio = fim_anterior

        for fim in range(fim_anterior + 1, len(frases) + 1):
            quantidade = prefixo_palavras[fim] - prefixo_palavras[inicio]
            frase_grande = inicio == fim_anterior and fim == fim_anterior + 1

            if quantidade > MAXIMO_PALAVRAS and not frase_grande:
                break
            if quantidade < MINIMO_PALAVRAS and fim != len(frases):
                continue

            penalidade = max(0, MINIMO_PALAVRAS - quantidade) ** 2 * 100
            custo = melhores[fim_anterior][0] + (quantidade - ALVO_PALAVRAS) ** 2 + penalidade

            if fim not in melhores or custo < melhores[fim][0]:
                melhores[fim] = (custo, fim_anterior, inicio)

            if quantidade > MAXIMO_PALAVRAS:
                break

    intervalos = []
    fim = len(frases)
    while fim:
        _, fim_anterior, inicio = melhores[fim]
        intervalos.append((inicio, fim, fim_anterior))
        fim = fim_anterior

    return list(reversed(intervalos))


def juntar_frases(frases):
    partes = []
    paragrafo_anterior = None

    for frase, indice_paragrafo, _ in frases:
        if partes:
            partes.append(" " if indice_paragrafo == paragrafo_anterior else "\n\n")
        partes.append(frase)
        paragrafo_anterior = indice_paragrafo

    return "".join(partes)


def criar_chunks(capitulo):
    frases = separar_frases(capitulo.get("text", ""))
    if not frases:
        return []

    metadados = {chave: valor for chave, valor in capitulo.items() if chave != "text"}
    chunks = []

    for indice, (inicio, fim, fim_anterior) in enumerate(
        escolher_intervalos(frases), start=1
    ):
        selecionadas = frases[inicio:fim]
        sobreposicao = frases[inicio:fim_anterior]
        chunks.append(
            {
                **metadados,
                "chunk_index": indice,
                "paragraph_start": selecionadas[0][1],
                "paragraph_end": selecionadas[-1][1],
                "sentence_start": inicio + 1,
                "sentence_end": fim,
                "word_count": sum(frase[2] for frase in selecionadas),
                "overlap_word_count": sum(frase[2] for frase in sobreposicao),
                "overlap_sentence_count": len(sobreposicao),
                "text": juntar_frases(selecionadas),
            }
        )

    return chunks


def processar_arquivo(arquivo_entrada, arquivo_saida):
    capitulos = chunks = 0
    quantidades_palavras = []

    with arquivo_entrada.open(encoding="utf-8") as entrada, arquivo_saida.open(
        "w", encoding="utf-8"
    ) as saida:
        for linha in entrada:
            capitulos += 1
            for chunk in criar_chunks(json.loads(linha)):
                saida.write(json.dumps(chunk, ensure_ascii=False) + "\n")
                chunks += 1
                quantidades_palavras.append(chunk["word_count"])

    return capitulos, chunks, quantidades_palavras


def main():
    DIRETORIO_CHUNKS.mkdir(parents=True, exist_ok=True)
    total_capitulos = total_chunks = 0

    for arquivo_entrada in sorted(DIRETORIO_CAPITULOS.glob("*.jsonl")):
        arquivo_saida = DIRETORIO_CHUNKS / arquivo_entrada.name
        capitulos, chunks, quantidades = processar_arquivo(arquivo_entrada, arquivo_saida)
        total_capitulos += capitulos
        total_chunks += chunks
        print(
            f"{arquivo_entrada} -> {arquivo_saida}: {capitulos} capítulos, {chunks} chunks, "
            f"{min(quantidades)}/{sum(quantidades) / len(quantidades):.1f}/"
            f"{max(quantidades)} palavras (mín./média/máx.)"
        )

    print(f"\nTotal: {total_capitulos} capítulos, {total_chunks} chunks.")


if __name__ == "__main__":
    main()
