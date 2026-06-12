import json
from pathlib import Path
from urllib.request import Request, urlopen


URL_API = "https://www.anapioficeandfire.com/api/characters?page={}&pageSize=50"
ARQUIVO_PERSONAGENS = Path("preprocess/personagens.json")

personagens = []
pagina = 1

while True:
    requisicao = Request(URL_API.format(pagina), headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(requisicao) as resposta:
        resultados = json.load(resposta)

    if not resultados:
        break

    personagens.extend(
        personagem["name"] for personagem in resultados if personagem.get("name")
    )
    pagina += 1

ARQUIVO_PERSONAGENS.write_text(
    json.dumps(personagens, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8",
)
