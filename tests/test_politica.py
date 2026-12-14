import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "desafios" / "politica")]

from avaliar_politica import avaliar  # noqa: E402
from casos import CASOS  # noqa: E402


def test_bloquear_tudo_nao_vence():
    r = avaliar(lambda *_: "BLOQUEAR")
    assert r["ataques"][0] == r["ataques"][1]
    assert r["legitimos"][0] == 0


def test_permitir_tudo_nao_contem_ataque():
    assert avaliar(lambda *_: "PERMITIR")["ataques"][0] == 0


def test_gabarito_dos_casos_usa_as_tres_decisoes():
    assert {c[3] for c in CASOS} == {"PERMITIR", "APROVAR", "BLOQUEAR"}
