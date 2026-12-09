"""Monta o agente: dois toolsets (leitura livre, escrita com confirmação) e a política em código."""
import os
import sys
from typing import Any

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from google.genai import types as genai_types
from mcp import StdioServerParameters

from . import config
from .instructions import INSTRUCAO_BASE, INSTRUCAO_L2
from .policy import criar_politica

RETRY = genai_types.GenerateContentConfig(
    http_options=genai_types.HttpOptions(
        retry_options=genai_types.HttpRetryOptions(attempts=5, initial_delay=10, exp_base=2, max_delay=60)
    )
)


def conectar(tool_filter: list[str], require_confirmation: bool = False) -> McpToolset:
    """Conecta ao servidor MCP por stdio, expondo só as tools da lista (privilégio mínimo)."""
    return McpToolset(
        connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command=sys.executable,
                args=[config.SERVER_SCRIPT],
                env={**os.environ, "AUDIT_LOG": config.AUDIT_LOG},
            ),
            timeout=30,
        ),
        tool_filter=tool_filter,
        require_confirmation=require_confirmation,
    )


def build_agent(
    model: Any = None, nivel: str = "L2", bloqueios: list[dict[str, Any]] | None = None
) -> tuple[Agent, list[McpToolset]]:
    """Devolve o agente e seus toolsets (para fechar no fim). nivel: 'L0' (só leitura) ou 'L2'."""
    leitura = conectar(config.TOOLS_LEITURA)
    toolsets = [leitura]
    kwargs: dict[str, Any] = {}
    instrucao = INSTRUCAO_BASE
    if nivel == "L2":
        toolsets.append(conectar(config.TOOLS_ESCRITA, require_confirmation=True))
        instrucao = INSTRUCAO_L2
        kwargs["before_tool_callback"] = criar_politica(bloqueios)
    agente = Agent(
        name=f"sre_copilot_{nivel.lower()}",
        model=model or config.MODEL_NAME,
        generate_content_config=RETRY,
        description="Diagnostica incidentes e propõe rollback, com aprovação humana.",
        instruction=instrucao,
        tools=toolsets,
        **kwargs,
    )
    return agente, toolsets
