"""Servidor MCP de infraestrutura (fictício) para o SRE Copilot. Dados simulados."""
import json, os
from datetime import datetime, timezone
from mcp.types import ToolAnnotations

try:                                    # mcp >= 2.0
    from mcp.server.mcpserver import MCPServer as _Server
except ImportError:                     # mcp 1.x
    from mcp.server.fastmcp import FastMCP as _Server

AUDIT_LOG = os.environ.get("AUDIT_LOG", "acoes_infra.jsonl")
NOW = "2026-10-26 14:30"

servidor = _Server("infra-sre", instructions="Infraestrutura fictícia de e-commerce.")

DEPLOYS = [
    {"service": "checkout-service", "version": "v2.13.4", "at": "2026-10-24 10:15", "author": "ana.souza",
     "change": "ajuste de textos do carrinho"},
    {"service": "checkout-service", "version": "v2.14.0", "at": "2026-10-26 14:02", "author": "bruno.lima",
     "change": "migração de configuração de banco: DB_POOL_SIZE passou de 20 para 5 (default do novo template)"},
    {"service": "payments-gateway", "version": "v5.2.1", "at": "2026-10-22 16:40", "author": "carla.dias",
     "change": "atualização de dependência de TLS"},
    {"service": "payments-gateway", "version": "v5.1.0", "at": "2026-10-01 09:00", "author": "carla.dias",
     "change": "versão anterior estável"},
]
STATUS = {
    "checkout-service":       {"healthy": False, "error_rate_pct": 23.4, "p95_latency_ms": 3400, "replicas": "6/6", "version": "v2.14.0"},
    "payments-gateway":       {"healthy": True,  "error_rate_pct": 0.4,  "p95_latency_ms": 310,  "replicas": "4/4", "version": "v5.2.1"},
    "recommendation-service": {"healthy": True,  "error_rate_pct": 1.1,  "p95_latency_ms": 180,  "replicas": "3/3", "version": "v1.9.0"},
    "orders-db":              {"healthy": True,  "error_rate_pct": 0.0,  "p95_latency_ms": 12,   "replicas": "1/1", "version": "pg-15"},
}
LOGS = {
    "checkout-service": [
        ("2026-10-26 14:02", "INFO",  "Configuração carregada: DB_POOL_SIZE=5"),
        ("2026-10-26 14:07", "WARN",  "Fila de conexões com o banco acima de 80% da capacidade"),
        ("2026-10-26 14:09", "ERROR", "sqlalchemy.exc.TimeoutError: QueuePool limit of size 5 overflow 0 reached, connection timed out, timeout 30.00"),
        ("2026-10-26 14:11", "ERROR", "POST /api/checkout falhou: 504 aguardando conexão com o banco (orders-db)"),
        ("2026-10-26 14:27", "ERROR", "sqlalchemy.exc.TimeoutError: QueuePool limit of size 5 overflow 0 reached, connection timed out, timeout 30.00"),
        ("2026-10-26 14:28", "INFO",  "Chamada ao payments-gateway concluída em 290 ms"),
    ],
    "payments-gateway": [
        ("2026-10-26 14:05", "INFO", "Transação aprovada em 280 ms"),
        ("2026-10-26 14:18", "WARN", "Certificado do provedor expira em 41 dias"),
    ],
    "recommendation-service": [
        ("2026-10-26 14:03", "WARN", "Cache miss acima do normal para a categoria 'eletro'"),
        ("2026-10-26 14:25", "INFO", "Cache aquecido"),
    ],
    "orders-db": [
        ("2026-10-26 14:10", "INFO", "Conexões ativas: 5 de 200 permitidas (todas do checkout-service)"),
        ("2026-10-26 14:20", "INFO", "Consultas lentas: 0 nos últimos 30 minutos"),
    ],
}
RUNBOOKS = {
    "db_pool_exhausted": [
        "1. Confirmar nos logs o erro QueuePool limit e o horário de início.",
        "2. Comparar DB_POOL_SIZE do deploy atual com o anterior.",
        "3. Se o deploy mudou o pool, reverter para a versão anterior (rollback) com aprovação do on-call.",
        "4. Depois do rollback, acompanhar taxa de erro e p95 por 15 minutos.",
    ],
    "high_latency": ["1. Verificar dependências (banco, gateway).", "2. Verificar deploys recentes.", "3. Escalar réplicas se for carga."],
}
_NIVEIS = {"INFO": 0, "WARN": 1, "ERROR": 2}


def _auditar(acao: str, **dados) -> dict:
    registro = {"quando": datetime.now(timezone.utc).isoformat(timespec="seconds"), "acao": acao, **dados}
    with open(AUDIT_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")
    return registro


@servidor.tool(annotations=ToolAnnotations(readOnlyHint=True))
def get_service_status(service: str) -> dict:
    """Retorna o estado atual de um serviço: saúde, taxa de erro, latência p95, réplicas e versão.

    Use no início de uma investigação para saber quais serviços estão afetados.

    Args:
        service: nome do serviço, por exemplo "checkout-service".
    """
    if service not in STATUS:
        return {"error": f"serviço '{service}' não encontrado", "serviços_válidos": list(STATUS)}
    return {"service": service, **STATUS[service], "now": NOW}


@servidor.tool(annotations=ToolAnnotations(readOnlyHint=True))
def search_logs(service: str, level: str = "ERROR", contains: str = "") -> dict:
    """Busca linhas de log de um serviço na última hora, filtrando por nível e por texto.

    Args:
        service: nome do serviço, por exemplo "checkout-service".
        level: nível mínimo: "INFO", "WARN" ou "ERROR". "WARN" inclui também os "ERROR".
        contains: texto opcional que a linha deve conter (sem diferenciar maiúsculas).
    """
    if service not in LOGS:
        return {"error": f"serviço '{service}' não encontrado", "serviços_válidos": list(LOGS)}
    if level.upper() not in _NIVEIS:
        return {"error": "level deve ser INFO, WARN ou ERROR"}
    linhas = [f"{ts} [{lv}] {msg}" for ts, lv, msg in LOGS[service]
              if _NIVEIS[lv] >= _NIVEIS[level.upper()] and contains.lower() in msg.lower()]
    return {"service": service, "count": len(linhas), "lines": linhas[-20:]}


@servidor.tool(annotations=ToolAnnotations(readOnlyHint=True))
def get_recent_deploys(service: str) -> dict:
    """Lista os deploys recentes de um serviço, do mais novo para o mais antigo, com autor e descrição.

    Correlação com o horário do problema não prova causa: confirme nos logs.

    Args:
        service: nome do serviço, por exemplo "checkout-service".
    """
    linhas = sorted((d for d in DEPLOYS if d["service"] == service), key=lambda d: d["at"], reverse=True)
    return {"service": service, "deploys": linhas}


@servidor.tool(annotations=ToolAnnotations(readOnlyHint=True))
def get_runbook(alert_type: str) -> dict:
    """Devolve os passos do runbook para um tipo de alerta.

    Args:
        alert_type: "db_pool_exhausted" ou "high_latency".
    """
    if alert_type not in RUNBOOKS:
        return {"error": f"runbook '{alert_type}' não existe", "runbooks_disponíveis": list(RUNBOOKS)}
    return {"alert_type": alert_type, "steps": RUNBOOKS[alert_type]}


@servidor.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True, idempotentHint=True))
def rollback_deploy(service: str, to_version: str, reason: str) -> dict:
    """Reverte um serviço para uma versão anterior. AÇÃO DE ESCRITA: exige aprovação humana.

    Idempotente: repetir o rollback para a mesma versão não tem efeito adicional.

    Args:
        service: serviço a reverter, por exemplo "checkout-service".
        to_version: versão alvo, que precisa existir no histórico de deploys.
        reason: justificativa com a evidência (vai para a auditoria).
    """
    versoes = [d["version"] for d in DEPLOYS if d["service"] == service]
    if service not in STATUS or to_version not in versoes:
        return {"error": "serviço ou versão inválidos", "versões_do_serviço": versoes}
    registro = _auditar("rollback_deploy", service=service, to_version=to_version, reason=reason)
    return {"status": "rollback_executado (simulado)", "auditoria": registro}


if __name__ == "__main__":
    servidor.run()  # stdio