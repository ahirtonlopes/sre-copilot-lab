import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ / "desafios" / "grafos")]

import avaliar_grafos  # noqa: E402


def test_ponto_de_partida_do_aluno_e_parcial_sem_falso_positivo():
    acertos, esperados, falsos = avaliar_grafos.pontuar()
    assert 0 < acertos < esperados and falsos == 0
