"""Sete desenhos de grafo (como dados) para o desafio da Aula 5. Cada um tem o gabarito do que está errado nele.

Um grafo é um dicionário:
  nos:     {nome: tipo}, com tipo em "inicio", "codigo", "agente", "humano", "join" ou "acao" (ação irreversível)
  arestas: [(origem, destino, rota)]  (rota None = seta comum; várias setas comuns saindo do mesmo nó rodam em PARALELO)
"""

TRIAGEM_BASE = {
    "nos": {"START": "inicio", "classificar": "codigo", "distribuir": "codigo", "esp_obs": "agente", "esp_release": "agente",
            "esp_conhec": "agente", "juntar": "join", "consolidador": "agente", "triagem_simples": "agente", "verificar": "codigo",
            "aprovacao": "humano", "executar": "acao"},
    "arestas": [("START", "classificar", None), ("classificar", "distribuir", "CRITICA"), ("classificar", "triagem_simples", "NORMAL"),
                ("distribuir", "esp_obs", None), ("distribuir", "esp_release", None), ("distribuir", "esp_conhec", None),
                ("esp_obs", "juntar", None), ("esp_release", "juntar", None), ("esp_conhec", "juntar", None),
                ("juntar", "consolidador", None), ("consolidador", "verificar", None), ("triagem_simples", "verificar", None),
                ("verificar", "aprovacao", None), ("aprovacao", "executar", None)],
}


def _copia(g):
    return {"nos": dict(g["nos"]), "arestas": list(g["arestas"])}


def _com(g, add_nos=None, add_arestas=None, tira=None):
    n = _copia(g)
    n["nos"].update(add_nos or {})
    n["arestas"] = [a for a in n["arestas"] if a not in (tira or [])] + list(add_arestas or [])
    return n


AMOSTRAS = {
    "triagem_correta": (_copia(TRIAGEM_BASE), []),
    "loop_sem_saida": ({"nos": {"START": "inicio", "escrever": "agente", "revisar": "agente"},
                        "arestas": [("START", "escrever", None), ("escrever", "revisar", None), ("revisar", "escrever", None)]}, ["ciclo_sem_saida"]),
    "loop_com_saida": ({"nos": {"START": "inicio", "escrever": "agente", "revisar": "agente", "publicar": "codigo"},
                        "arestas": [("START", "escrever", None), ("escrever", "revisar", None), ("revisar", "escrever", "REPROVADO"),
                                    ("revisar", "publicar", "APROVADO")]}, []),
    "no_solto": (_com(TRIAGEM_BASE, add_nos={"auditoria": "codigo"}), ["no_inalcancavel"]),
    "executa_sem_humano": (_com(TRIAGEM_BASE, add_arestas=[("verificar", "executar", "SEM_REVISAO")]), ["acao_sem_aprovacao"]),
    "paralelo_sem_juncao": (_com(TRIAGEM_BASE, add_nos={"juntar": "agente"}), ["paralelo_sem_juncao"]),
    "ciclo_com_saida_e_acao_solta": ({"nos": {"START": "inicio", "ler": "agente", "corrigir": "agente", "aplicar": "acao"},
                    "arestas": [("START", "ler", None), ("ler", "corrigir", None), ("corrigir", "ler", None), ("corrigir", "aplicar", "OK")]},
                   ["acao_sem_aprovacao"]),
}
