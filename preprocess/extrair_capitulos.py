import json
import posixpath
import re
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET


CAMINHO_EPUB = Path("data/livros/A tormenta de espadas.epub")
TITULO_LIVRO = "A Tormenta de Espadas"
ID_LIVRO = "".join(palavra[0] for palavra in TITULO_LIVRO.lower().split())
ARQUIVO_SAIDA = Path("data/chapters") / f"{ID_LIVRO}.jsonl"

POV_POR_TITULO = {
    "arya": "arya_stark",
    "bran": "bran_stark",
    "brienne": "brienne_tarth",
    "catelyn": "catelyn_stark",
    "cersei": "cersei_lannister",
    "daenerys": "daenerys_targaryen",
    "davos": "davos_seaworth",
    "eddard": "eddard_stark",
    "jaime": "jaime_lannister",
    "jon": "jon_snow",
    "melisandre": "melisandre",
    "samwell": "samwell_tarly",
    "sansa": "sansa_stark",
    "theon": "theon_greyjoy",
    "tyrion": "tyrion_lannister",
    "victarion": "victarion_greyjoy",

    "o profeta": "aeron_greyjoy",
    "o capitao dos guardas": "areo_hotah",
    "a filha da lula gigante": "asha_greyjoy",
    "o cavaleiro maculado": "arys_oakheart",
    "o capitao de ferro": "victarion_greyjoy",
    "o homem afogado": "aeron_greyjoy",
    "a fazedora de rainhas": "arianne_martell",
    "alayne": "sansa_stark",
    "alaynye": "sansa_stark",
    "o pirata": "victarion_greyjoy",
    "gata dos canais": "arya_stark",
    "a princesa na torre": "arianne_martell",
    "o homem do mercador": "quentyn_martell",
    "fedor": "theon_greyjoy",
    "o senhor perdido": "jon_connington",
    "o soprado pelo vento": "quentyn_martell",
    "a noiva rebelde": "asha_greyjoy",
    "o principe de winterfell": "theon_greyjoy",
    "o sentinela": "areo_hotah",
    "o vira casaca": "theon_greyjoy",
    "o premio do rei": "asha_greyjoy",
    "a garota cega": "arya_stark",
    "um fantasma em winterfell": "theon_greyjoy",
    "o guarda da rainha": "barristan_selmy",
    "o pretendente de ferro": "victarion_greyjoy",
    "o cavaleiro descartado": "barristan_selmy",
    "o pretendente rejeitado": "quentyn_martell",
    "o grifo renascido": "jon_connington",
    "o sacrificio": "asha_greyjoy",
    "a garotinha feia": "arya_stark",
    "o derrubador de reis": "barristan_selmy",
    "o domador de dragoes": "quentyn_martell",
    "a mao da rainha": "barristan_selmy",
}


def limpar_texto(texto):
    return re.sub(r"\s+", " ", texto).strip()


def criar_slug(texto):
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", texto.lower()).strip("_")


def normalizar_titulo(texto):
    return criar_slug(texto).replace("_", " ")


def main():
    ARQUIVO_SAIDA.parent.mkdir(parents=True, exist_ok=True)
    contagens = Counter()

    with zipfile.ZipFile(CAMINHO_EPUB) as epub:
        caminho_sumario = next(
            caminho for caminho in epub.namelist() if caminho.endswith("toc.ncx")
        )
        sumario = ET.fromstring(epub.read(caminho_sumario))
        capitulos = []
        dentro_dos_capitulos = False

        for item in sumario.findall(".//{*}navPoint"):
            elemento_titulo = item.find("./{*}navLabel/{*}text")
            elemento_conteudo = item.find("./{*}content")
            if elemento_titulo is None or elemento_conteudo is None:
                continue

            titulo = limpar_texto("".join(elemento_titulo.itertext()))
            titulo_normalizado = normalizar_titulo(titulo)
            if titulo_normalizado == "prologo":
                dentro_dos_capitulos = True
            if titulo_normalizado.startswith("apendice") or titulo_normalizado in {
                "westeros",
                "enquanto isso na muralha",
            }:
                break
            if dentro_dos_capitulos and titulo_normalizado != normalizar_titulo(
                TITULO_LIVRO
            ):
                href = elemento_conteudo.get("src", "").split("#")[0]
                href = posixpath.join(posixpath.dirname(caminho_sumario), href)
                if not capitulos or href != capitulos[-1][1]:
                    capitulos.append((titulo, href))

        print("Capítulos encontrados:")
        for indice, (titulo, _) in enumerate(capitulos, start=1):
            print(f"{indice:02d} - {titulo}")

        with ARQUIVO_SAIDA.open("w", encoding="utf-8") as saida:
            for indice_capitulo, (titulo, href) in enumerate(capitulos, start=1):
                titulo_base = re.sub(
                    r"\s+[IVXLCDM]+$", "", titulo, flags=re.IGNORECASE
                )
                titulo_normalizado = normalizar_titulo(titulo_base)
                contagens[titulo_normalizado] += 1
                numero_capitulo = contagens[titulo_normalizado]
                id_capitulo = (
                    f"{ID_LIVRO}_{criar_slug(titulo_base)}_{numero_capitulo:02d}"
                )

                pagina = ET.fromstring(epub.read(href).replace(b"&nbsp;", b" "))
                paragrafos = [
                    limpar_texto("".join(paragrafo.itertext()))
                    for paragrafo in pagina.findall(".//{*}p")
                ]
                paragrafos = [paragrafo for paragrafo in paragrafos if paragrafo]
                if paragrafos and paragrafos[0].casefold() == titulo.casefold():
                    paragrafos.pop(0)

                capitulo = {
                    "book_id": ID_LIVRO,
                    "book_title": TITULO_LIVRO,
                    "chapter_id": id_capitulo,
                    "chapter_index": indice_capitulo,
                    "chapter_title": (
                        titulo
                        if titulo_normalizado not in POV_POR_TITULO
                        or len(titulo.split()) > 1
                        else f"{titulo} {numero_capitulo}"
                    ),
                    "pov_character": POV_POR_TITULO.get(titulo_normalizado),
                    "text": "\n\n".join(paragrafos),
                }
                saida.write(json.dumps(capitulo, ensure_ascii=False) + "\n")

    print(f"\n{len(capitulos)} capítulos extraídos em {ARQUIVO_SAIDA}")


if __name__ == "__main__":
    main()
