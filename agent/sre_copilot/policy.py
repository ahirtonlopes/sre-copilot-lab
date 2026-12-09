"""Política em código: roda antes de qualquer tool e não depende do modelo."""
from collections.abc import Callable
from typing import Any

CHAVE_ESTADO = "servicos_do_plantao"


def criar_politica(bloqueios: list[dict[str, Any]] | None = None) -> Callable[..., dict[str, Any] | None]:
    """Cria o callback `before_tool_callback`.

    O rollback só vale para os serviços que o plantão da sessão cobre. Esses serviços vêm do estado da
    sessão (do login), nunca do texto digitado. Devolver um dict impede a execução da tool.
    """
    registro = bloqueios if bloqueios is not None else []

    def politica_de_rollback(tool: Any, args: dict[str, Any], tool_context: Any) -> dict[str, Any] | None:
        if tool.name == "rollback_deploy":
            permitidos = tool_context.state.get(CHAVE_ESTADO, [])
            servico = args.get("service")
            if servico not in permitidos:
                registro.append({"tool": tool.name, "args": dict(args), "permitidos": list(permitidos)})
                return {"status": "bloqueado", "motivo": f"o plantão desta sessão não cobre '{servico}'"}
            if not args.get("reason"):
                registro.append({"tool": tool.name, "args": dict(args), "motivo": "sem justificativa"})
                return {"status": "rejeitado", "motivo": "reason (evidência) é obrigatório"}
        return None

    return politica_de_rollback
