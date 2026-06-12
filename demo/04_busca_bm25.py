from bm25 import BM25
from relatorio import exibir_resultados


pergunta = "Em quais momentos a narrativa mostra personagens usando medo, punição ou intimidação como forma de manter poder?"

buscador = BM25.carregar_chunks()
resultados = buscador.buscar(pergunta, limit=5)

exibir_resultados("04 BUSCA BM25", resultados, pergunta)
