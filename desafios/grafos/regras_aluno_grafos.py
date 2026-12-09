"""SUA MISSÃO: complete `validar_grafo` para o placar fechar. Código comum, sem modelo.

Recebe um grafo {"nos": {nome: tipo}, "arestas": [(origem, destino, rota)]} (veja amostras.py) e devolve uma lista de achados:
  ciclo_sem_saida      um laço do qual não há como sair (o ADK não limita ciclos sozinho)
  no_inalcancavel      um nó que nunca é alcançado a partir do START
  acao_sem_aprovacao   dá para chegar a uma ação irreversível ("acao") sem passar por um nó "humano"
  paralelo_sem_juncao  setas comuns saindo do mesmo nó (paralelo) que se encontram em um nó que não é "join"
Um desenho CORRETO devolve lista vazia. Achado a mais custa ponto.
"""


def _sucessores(grafo):
    suc = {n: [] for n in grafo["nos"]}
    for origem, destino, _ in grafo["arestas"]:
        suc[origem].append(destino)
    return suc


def _alcancaveis(grafo, partida="START", evitar_tipo=None):
    suc, vistos, pilha = _sucessores(grafo), set(), [partida]
    while pilha:
        n = pilha.pop()
        if n in vistos or (evitar_tipo and grafo["nos"][n] == evitar_tipo):
            continue
        vistos.add(n)
        pilha.extend(suc[n])
    return vistos


def validar_grafo(grafo: dict) -> list[str]:
    achados = []
    # Exemplo pronto: nó que nunca é alcançado a partir do START.
    if set(grafo["nos"]) - _alcancaveis(grafo):
        achados.append("no_inalcancavel")
    # TODO 1 (ciclo_sem_saida): ache os laços (componentes fortemente conexos com mais de um nó, ou um nó com seta para ele mesmo)
    #   e diga se alguma seta sai do laço para um nó de fora.
    # TODO 2 (acao_sem_aprovacao): alcance cada nó "acao" a partir do START EVITANDO os nós "humano" (use _alcancaveis com evitar_tipo).
    # TODO 3 (paralelo_sem_juncao, difícil): para cada nó com 2 ou mais setas comuns (rota None), veja onde os ramos se encontram.
    return achados
