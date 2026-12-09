"""SUA MISSÃO: complete este arquivo para o placar chegar a 100%.

`verificar_extra` recebe o diff de um PR (texto no formato `git diff`) e devolve uma lista de Achado.
O placar (avaliar.py) soma o que o verificador da aula já acha com o que você acrescentar aqui.

Regras do jogo:
- cada PR tem uma lista de achados esperados (veja o placar para saber quais faltam);
- o PR 102 é limpo: acusar o 102 é falso positivo e custa pontos;
- use as dicas em desafios/README.md. Código comum, sem modelo: o pipeline valida.
"""
import re

from sre_copilot.verificador import Achado, _arquivos


def verificar_extra(diff: str) -> list[Achado]:
    achados: list[Achado] = []
    for arquivo, linhas in _arquivos(diff).items():
        for ln in linhas:
            # Exemplo pronto (PR 106): timeout zero significa "sem limite".
            if re.match(r"\s*REQUEST_TIMEOUT_MS\s*=\s*0\s*$", ln):
                achados.append(Achado("timeout_invalido", "bloqueante", f"{arquivo}: REQUEST_TIMEOUT_MS=0"))
            # TODO 1 (PR 105): detectar segredo no código (dica: nomes com KEY/TOKEN/SECRET e valor sk_live_/AKIA).
            # TODO 2 (PR 104): detectar dependência suspeita (dica: lista de nomes permitidos; 'reqeusts' não está nela).
            # TODO 3 (PR 107): detectar `uses: dono/acao@ref` em workflow quando ref não é um SHA de 40 hex.
    return achados
