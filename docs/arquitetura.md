# Arquitetura

```mermaid
flowchart LR
    A[Alerta ou PR] --> B[SRE Copilot<br/>ADK + Gemini]
    B -->|before_tool_callback| P{Política em código}
    P --> T1[Toolset de leitura<br/>sem confirmação]
    P --> T2[Toolset de escrita<br/>require_confirmation]
    T1 --> S[Servidor MCP]
    T2 -->|aprovação humana| S
    S --> E[(Ambiente simulado<br/>ou cluster real)]
    S --> L[(Auditoria .jsonl)]
```

- **Host e cliente:** `agent/sre_copilot/` (o agente ADK e o `McpToolset`).
- **Servidor:** `sim/infra_mcp_server.py` (stdio). Em produção, o mesmo desenho com Streamable HTTP e autenticação.
- **Política:** `agent/sre_copilot/policy.py`, testada sem modelo.
- **Auditoria:** gravada pelo servidor, não pelo agente.
