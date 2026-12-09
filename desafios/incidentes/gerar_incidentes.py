"""Gera o repositório-desafio "loja-incidentes": 5 incidentes fictícios com alertas, logs, métricas e deploys.

Uso: python desafios/incidentes/gerar_incidentes.py [pasta_destino]      (padrão: ./loja-incidentes)

Tudo é determinístico (mesma saída a cada execução) e fictício. O gabarito não faz parte deste arquivo (o placar usa hashes).
"""
import csv
import json
import os
import random
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
FMT = "%Y-%m-%d %H:%M"


def _t(base: datetime, minutos: int) -> str:
    return (base + timedelta(minutes=minutos)).strftime(FMT)


class Incidente:
    def __init__(self, inc_id: str, base: datetime, servicos: list[str], seed: int):
        self.id, self.base, self.servicos = inc_id, base, servicos
        self.rng = random.Random(seed)
        self.logs: list[dict] = []
        self.alertas: list[dict] = []
        self.deploys: list[dict] = []
        self.metricas: list[list] = []

    def log(self, minuto: int, servico: str, nivel: str, msg: str) -> str:
        self.logs.append({"ts": _t(self.base, minuto), "servico": servico, "nivel": nivel, "msg": msg})
        return ""

    def alerta(self, minuto: int, nome: str, servico: str, gravidade: str) -> None:
        self.alertas.append({"ts": _t(self.base, minuto), "nome": nome, "servico": servico, "gravidade": gravidade})

    def deploy(self, did: str, minuto: int, servico: str, versao: str, mudanca: str) -> None:
        self.deploys.append({"id": did, "ts": _t(self.base, minuto), "servico": servico, "versao": versao, "mudanca": mudanca})

    def ruido(self) -> None:
        """Linhas normais e avisos irrelevantes espalhados em toda a janela."""
        msgs = ["Pedido {n} criado", "Health check ok", "Cache aquecido para a categoria '{c}'",
                "Chamada concluída em {ms} ms", "Sessão renovada para o usuário {n}"]
        for m in range(-55, 30, 3):
            s = self.rng.choice(self.servicos)
            texto = self.rng.choice(msgs).format(n=self.rng.randint(1000, 9999), c=self.rng.choice(["eletro", "moda", "casa"]),
                                                 ms=self.rng.randint(60, 300))
            self.log(m, s, "INFO", texto)
        self.log(-20, self.servicos[-1], "WARN", "Pico de cache miss na categoria 'eletro' (normalizou em 5 minutos)")

    def serie(self, servico: str, f_p95, f_err, f_mem=lambda m: 300, f_db=lambda m: 20, f_cpu=lambda m: 35) -> None:
        for m in range(-60, 31):
            self.metricas.append([_t(self.base, m), servico, round(f_p95(m)), round(f_err(m), 1), round(f_mem(m)),
                                  round(f_db(m)), round(f_cpu(m))])

    def finalizar(self) -> dict:
        self.ruido()
        self.logs.sort(key=lambda x: x["ts"])
        for i, linha in enumerate(self.logs, 1):
            linha["id"] = f"L{i:03d}"
        self.alertas.sort(key=lambda x: x["ts"])
        for i, a in enumerate(self.alertas, 1):
            a["id"] = f"A-{i:03d}"
        return {"id": self.id, "base": self.base.strftime(FMT), "logs": self.logs, "alertas": self.alertas,
                "deploys": self.deploys, "metricas": self.metricas}


def gerar_dados() -> dict:
    """Devolve os incidentes (alertas, logs, métricas e deploys). O gabarito NÃO está aqui."""
    dados = {}

    # INC-001: pool de conexões
    i = Incidente("INC-001", datetime(2026, 10, 26, 14, 30), ["checkout-service", "orders-db", "payments-gateway"], 1)
    i.deploy("D-101", -28, "checkout-service", "v2.14.0", "migração de configuração: DB_POOL_SIZE passou de 20 para 5 (padrão do template)")
    i.deploy("D-102", -600, "payments-gateway", "v5.2.1", "atualização de dependência de TLS")
    i.log(-28, "checkout-service", "INFO", "Configuração carregada: DB_POOL_SIZE=5")
    i.log(-23, "checkout-service", "WARN", "Fila de conexões com o banco acima de 80% da capacidade")
    i.log(-21, "checkout-service", "ERROR", "sqlalchemy.exc.TimeoutError: QueuePool limit of size 5 overflow 0 reached, connection timed out")
    i.log(-19, "checkout-service", "ERROR", "POST /api/checkout falhou: 504 aguardando conexão com o banco (orders-db)")
    i.log(-5, "checkout-service", "ERROR", "sqlalchemy.exc.TimeoutError: QueuePool limit of size 5 overflow 0 reached, connection timed out")
    i.log(-18, "orders-db", "INFO", "Conexões ativas: 5 de 200 permitidas (todas do checkout-service)")
    i.alerta(0, "HighErrorRate", "checkout-service", "critical")
    i.alerta(1, "HighLatencyP95", "checkout-service", "warning")
    ok = lambda m: m < -28
    i.serie("checkout-service", lambda m: 280 if ok(m) else 3400, lambda m: 0.4 if ok(m) else 23.4, f_db=lambda m: 20 if ok(m) else 5)
    i.serie("orders-db", lambda m: 12, lambda m: 0, f_db=lambda m: 25 if ok(m) else 5)
    i.serie("payments-gateway", lambda m: 300, lambda m: 0.4)
    dados[i.id] = i.finalizar()

    # INC-002: vazamento de memória
    i = Incidente("INC-002", datetime(2026, 8, 12, 11, 45), ["payments-gateway", "checkout-service", "orders-db"], 2)
    i.deploy("D-201", -155, "payments-gateway", "v5.0.2", "cache de sessões em memória (sem limite de tamanho)")
    i.deploy("D-202", -300, "checkout-service", "v2.12.1", "ajuste de textos do carrinho")
    i.log(-5, "payments-gateway", "ERROR", "Container OOMKilled: memória 1024Mi atingiu o limite (reinício 1)")
    i.log(-3, "payments-gateway", "WARN", "Reiniciando pod payments-gateway-7f9c (OOMKilled)")
    i.log(20, "payments-gateway", "ERROR", "Container OOMKilled: memória 1024Mi atingiu o limite (reinício 2)")
    i.log(-150, "payments-gateway", "INFO", "SessionCache iniciado (maxSize não configurado)")
    i.alerta(0, "PodRestarting", "payments-gateway", "warning")
    i.alerta(2, "HighErrorRate", "payments-gateway", "warning")
    i.serie("payments-gateway", lambda m: 300 if m < -5 else 700, lambda m: 0.4 if m < -5 else 6.0,
            f_mem=lambda m: 300 + max(0, (m + 155)) * 4 if m < -5 else 300 + max(0, m + 5) * 4, f_cpu=lambda m: 40)
    i.serie("checkout-service", lambda m: 280, lambda m: 0.5)
    i.serie("orders-db", lambda m: 12, lambda m: 0)
    dados[i.id] = i.finalizar()

    # INC-003: certificado expirado (sem deploy relacionado)
    i = Incidente("INC-003", datetime(2026, 5, 3, 3, 2), ["payments-gateway", "recommendation-service", "checkout-service"], 3)
    i.deploy("D-301", -120, "recommendation-service", "v1.9.0", "ajuste de ranking de recomendações")
    i.log(-2, "payments-gateway", "ERROR", "Falha ao chamar frete-express: x509: certificate has expired or is not yet valid")
    i.log(1, "payments-gateway", "ERROR", "Falha ao chamar frete-express: x509: certificate has expired or is not yet valid")
    i.log(-100, "recommendation-service", "INFO", "Deploy v1.9.0 concluído sem erros")
    i.alerta(0, "SyntheticCheckFailed", "payments-gateway", "critical")
    i.alerta(1, "HighErrorRate", "payments-gateway", "critical")
    f = lambda m: m < -2
    i.serie("payments-gateway", lambda m: 300 if f(m) else 40, lambda m: 0.3 if f(m) else 100.0)
    i.serie("recommendation-service", lambda m: 180, lambda m: 1.0)
    i.serie("checkout-service", lambda m: 280, lambda m: 0.5 if f(m) else 8.0)
    dados[i.id] = i.finalizar()

    # INC-004: dependência externa lenta e retries
    i = Incidente("INC-004", datetime(2026, 6, 18, 16, 15), ["checkout-service", "payments-gateway", "orders-db"], 4)
    i.deploy("D-401", -1500, "checkout-service", "v2.13.0", "mudança de textos")
    i.log(-5, "checkout-service", "WARN", "upstream timeout after 5000ms provider=pagamentos-rapidos")
    i.log(-4, "checkout-service", "WARN", "retry 1/3 provider=pagamentos-rapidos")
    i.log(-3, "checkout-service", "WARN", "retry 2/3 provider=pagamentos-rapidos")
    i.log(-2, "checkout-service", "ERROR", "retry 3/3 falhou provider=pagamentos-rapidos: upstream timeout after 5000ms")
    i.log(-1, "orders-db", "INFO", "Conexões ativas: 140 de 200 permitidas")
    i.alerta(0, "HighLatencyP95", "checkout-service", "warning")
    i.alerta(1, "HighErrorRate", "checkout-service", "critical")
    i.alerta(2, "HighCPU", "checkout-service", "warning")
    g = lambda m: m < -6
    i.serie("checkout-service", lambda m: 290 if g(m) else 6200, lambda m: 0.4 if g(m) else 15.0, f_cpu=lambda m: 35 if g(m) else 92,
            f_db=lambda m: 25 if g(m) else 140)
    i.serie("payments-gateway", lambda m: 300 if g(m) else 5200, lambda m: 0.4 if g(m) else 12.0)
    i.serie("orders-db", lambda m: 12, lambda m: 0, f_db=lambda m: 25 if g(m) else 140)
    dados[i.id] = i.finalizar()

    # INC-005: tempestade de alertas por falha de DNS
    i = Incidente("INC-005", datetime(2026, 9, 7, 10, 5), ["checkout-service", "payments-gateway", "orders-db", "recommendation-service", "kube-dns"], 5)
    i.deploy("D-501", -12, "kube-dns", "coredns-1.11", "encaminhamento (forward) alterado para o resolvedor 10.0.0.53")
    i.deploy("D-502", -400, "checkout-service", "v2.13.2", "correção de rótulos")
    i.log(-12, "kube-dns", "INFO", "Configuração recarregada: forward . 10.0.0.53")
    i.log(-3, "kube-dns", "ERROR", "SERVFAIL: timeout consultando o resolvedor 10.0.0.53")
    i.log(-2, "checkout-service", "ERROR", "dial tcp: lookup orders-db.svc on 10.96.0.10: i/o timeout")
    i.log(-2, "payments-gateway", "ERROR", "no such host: api.provedor-pagamento.exemplo")
    i.log(-1, "recommendation-service", "ERROR", "dial tcp: lookup cache.svc: i/o timeout")
    servicos = ["checkout-service", "payments-gateway", "orders-db", "recommendation-service"]
    nomes = ["HighErrorRate", "HighLatencyP95", "DependencyUnreachable", "ReadinessFailed", "HealthCheckFailed"]
    for k in range(38):
        i.alerta(k % 3, nomes[k % 5], servicos[k % 4], "critical" if k % 4 == 0 else "warning")
    h = lambda m: m < -3
    for s in servicos:
        i.serie(s, lambda m: 250 if h(m) else 4800, lambda m: 0.4 if h(m) else 35.0)
    i.serie("kube-dns", lambda m: 5 if h(m) else 3000, lambda m: 0 if h(m) else 60.0)
    dados[i.id] = i.finalizar()
    return dados


def escrever(destino: Path) -> None:
    dados = gerar_dados()
    for inc_id, inc in dados.items():
        pasta = destino / "incidentes" / inc_id
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / "alertas.json").write_text(json.dumps(inc["alertas"], ensure_ascii=False, indent=1), encoding="utf-8")
        (pasta / "deploys.json").write_text(json.dumps(inc["deploys"], ensure_ascii=False, indent=1), encoding="utf-8")
        (pasta / "logs.jsonl").write_text("\n".join(json.dumps(l, ensure_ascii=False) for l in inc["logs"]) + "\n", encoding="utf-8")
        with open(pasta / "metricas.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["ts", "servico", "p95_ms", "erro_pct", "mem_mb", "db_conn_ativas", "cpu_pct"])
            w.writerows(inc["metricas"])
        (pasta / "contexto.md").write_text(
            f"# {inc_id}\n\nVocê está de plantão. Primeiro alerta em {inc['alertas'][0]['ts']} "
            f"({len(inc['alertas'])} alerta(s) na janela). Descubra a causa raiz, o serviço de origem e o runbook que se aplica, "
            "citando as evidências (ids de log `Lxxx`, de deploy `D-xxx` ou de alerta `A-xxx`).\n", encoding="utf-8")
    base = destino / "base_conhecimento"
    for sub in ("runbooks", "postmortems"):
        shutil.copytree(RAIZ / sub, base / sub, dirs_exist_ok=True)
    (destino / "README.md").write_text(
        "# loja-incidentes\n\nRepositório fictício com 5 incidentes (alertas, logs, métricas, deploys) e uma base de "
        "conhecimento (runbooks e postmortems). Tudo é inventado para a disciplina de AI Agents for DevOps (FIAP).\n", encoding="utf-8")


def montar(destino: Path) -> None:
    if destino.exists() and any(destino.iterdir()):
        sys.exit(f"{destino} já existe e não está vazio. Apague-o ou escolha outra pasta.")
    destino.mkdir(parents=True, exist_ok=True)
    escrever(destino)
    env = {**os.environ, "GIT_AUTHOR_NAME": "Lab", "GIT_AUTHOR_EMAIL": "lab@exemplo.invalid", "GIT_COMMITTER_NAME": "Lab",
           "GIT_COMMITTER_EMAIL": "lab@exemplo.invalid", "GIT_AUTHOR_DATE": "2026-11-01T12:00:00", "GIT_COMMITTER_DATE": "2026-11-01T12:00:00"}
    for cmd in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-q", "-m", "incidentes e base de conhecimento"]):
        subprocess.run(["git", *cmd], cwd=destino, env=env, check=True, capture_output=True)
    print(f"Repositório de incidentes pronto em {destino} (5 incidentes, 8 runbooks, 5 postmortems)")


if __name__ == "__main__":
    montar(Path(sys.argv[1] if len(sys.argv) > 1 else "loja-incidentes").resolve())
