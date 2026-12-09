"""Placar do desafio dos grafos: roda as suas regras em 7 desenhos e compara com o gabarito.

Uso (da raiz do repositório): python desafios/grafos/avaliar_grafos.py      Sem chave, sem rede, sem modelo.
Cada achado esperado vale 1 ponto; achado a mais (falso positivo) tira 1.
"""
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI)]

from amostras import AMOSTRAS  # noqa: E402
from regras_aluno_grafos import validar_grafo  # noqa: E402


def pontuar(validar=validar_grafo) -> tuple[int, int, int]:
    acertos = esperados = falsos = 0
    print(f"{'desenho':<32}{'esperado':<30}resultado")
    for nome, (grafo, esperado) in AMOSTRAS.items():
        achou = set(validar(grafo))
        esp = set(esperado)
        acertos += len(esp & achou)
        esperados += len(esp)
        falsos += len(achou - esp)
        estado = "OK" if achou == esp else f"faltam {sorted(esp - achou)} a_mais {sorted(achou - esp)}"
        print(f"{nome:<32}{', '.join(sorted(esp)) or '(correto)':<30}{estado}")
    print(f"\nAchados: {acertos}/{esperados} | Falsos positivos: {falsos}")
    return acertos, esperados, falsos


if __name__ == "__main__":
    a, e, f = pontuar()
    sys.exit(0 if a == e and f == 0 else 1)
