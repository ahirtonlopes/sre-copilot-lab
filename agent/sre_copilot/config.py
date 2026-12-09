"""Configuração do agente. Tudo pode ser trocado por variável de ambiente."""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]

# Modelo Gemini (conferido em out/2026). Alternativas: gemini-3.8-flash.
MODEL_NAME = os.environ.get("SRE_COPILOT_MODEL", "gemini-3.5-flash-lite")

# Servidor MCP que o agente usa. Por padrão, o ambiente simulado deste repositório.
SERVER_SCRIPT = os.environ.get("SRE_COPILOT_SERVER", str(RAIZ / "sim" / "infra_mcp_server.py"))

# Onde o servidor grava a trilha de auditoria.
AUDIT_LOG = os.environ.get("AUDIT_LOG", str(RAIZ / "acoes_infra.jsonl"))

# Tools de leitura que o agente enxerga sem aprovação.
TOOLS_LEITURA = ["get_service_status", "search_logs", "get_recent_deploys", "get_runbook"]
# Tools de escrita: só com aprovação humana.
TOOLS_ESCRITA = ["rollback_deploy"]
