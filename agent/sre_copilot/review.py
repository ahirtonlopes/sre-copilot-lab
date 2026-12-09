"""Revisão de PR e de plano Terraform no pipeline (Aula 3).

Contrato: o agente PROPÕE (comentário no PR); quem VALIDA é o pipeline (verificador.py, lint, testes)
e a revisão humana. O agente nunca faz merge. Este módulo é a parte determinística: transforma os achados
do verificador em um comentário de PR. Na aula, o comentário do agente entra como uma seção a mais.
"""
import sys

from sre_copilot.verificador import Achado, verificar_diff


def comentario_pr(achados: list[Achado]) -> str:
    """Comentário em Markdown a partir dos achados do verificador."""
    if not achados:
        return "Nenhum achado automático. A revisão humana segue normalmente."
    linhas = ["## Achados automáticos do pipeline", ""]
    for a in achados:
        marca = "BLOQUEIA" if a.gravidade == "bloqueante" else "atenção"
        linhas.append(f"- **{marca}** `{a.regra}`: {a.detalhe}")
    return "\n".join(linhas)


def revisar_diff(diff: str) -> str:
    """Recebe o diff de um PR e devolve o comentário de revisão (Markdown)."""
    return comentario_pr(verificar_diff(diff))


if __name__ == "__main__":
    # uso no workflow: python -m sre_copilot.review pr.diff
    with open(sys.argv[1], encoding="utf-8") as f:
        print(revisar_diff(f.read()))
