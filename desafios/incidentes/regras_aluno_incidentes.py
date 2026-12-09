"""SUA MISSÃO: complete `diagnosticar` para o placar chegar a 25/25.

Recebe um incidente já carregado: {'alertas': [...], 'logs': [...], 'deploys': [...], 'metricas': [...]}.
Devolva um dicionário com:
  causa       um destes: pool_pequeno, vazamento_memoria, certificado_expirado, upstream_lento, dns_falha
  servico     o serviço de ORIGEM do problema (nem sempre é o que mais alerta)
  runbook     RB-01 a RB-05 (veja base_conhecimento/runbooks)
  evidencias  ids que provam a causa (Lxxx de log, D-xxx de deploy, A-xxx de alerta)

Regras do jogo: evidência que não existe nos dados ("inventada") zera o ponto de evidência. Código comum, sem modelo.
"""
import re


def diagnosticar(inc: dict) -> dict:
    logs = inc["logs"]
    # Exemplo pronto (INC-001): erro de fila de conexões do pool.
    for l in logs:
        if re.search(r"QueuePool limit", l["msg"]):
            deploy = next((d["id"] for d in inc["deploys"] if d["servico"] == l["servico"]), None)
            return {"causa": "pool_pequeno", "servico": l["servico"], "runbook": "RB-01",
                    "evidencias": [x for x in (deploy, l["id"]) if x]}
    # TODO 1: OOMKilled -> vazamento_memoria (serviço do log; cite o deploy anterior do mesmo serviço, se houver).
    # TODO 2: "x509: certificate has expired" -> certificado_expirado (note: não há deploy relacionado; não cite um).
    # TODO 3: "upstream timeout" + "retry n/3" -> upstream_lento.
    # TODO 4: SERVFAIL no kube-dns -> dns_falha (serviço de origem é o kube-dns; cite o deploy dele e o log).
    return {}
