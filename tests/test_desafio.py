import asyncio
import importlib.util
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ / "desafios"), str(RAIZ / "agent")]

import montar  # noqa: E402


@pytest.fixture(scope="module")
def loja(tmp_path_factory):
    destino = tmp_path_factory.mktemp("lab") / "loja"
    montar.montar(destino)
    return destino


def _carregar(caminho: Path):
    spec = importlib.util.spec_from_file_location("regras_" + caminho.parent.name, caminho)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_loja_tem_uma_branch_por_pr(loja):
    import subprocess
    saida = subprocess.run(["git", "branch", "--format=%(refname:short)"], cwd=loja, capture_output=True, text=True).stdout
    assert set(saida.split()) == {"main", *[f"pr-{k}" for k in montar.PRS]}


def test_ponto_de_partida_do_aluno_tem_lacunas_mas_nenhum_falso_positivo(loja):
    import avaliar
    acertos, esperados, falsos = avaliar.pontuar(loja)
    assert acertos < esperados and falsos == 0


def test_revisor_com_llm_simulado(loja):
    import revisar_agente
    from conftest import FakeLlm
    texto = asyncio.run(revisar_agente.revisar("105-segredo", loja, modelo=FakeLlm()))
    assert texto.startswith("simulado")
