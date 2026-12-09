import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ / "desafios" / "incidentes"), str(RAIZ / "agent")]

import avaliar_incidentes as avaliar  # noqa: E402
import gerar_incidentes as gerar  # noqa: E402


@pytest.fixture(scope="module")
def loja(tmp_path_factory):
    destino = tmp_path_factory.mktemp("inc") / "loja"
    gerar.montar(destino)
    return destino


def test_dados_deterministicos():
    assert gerar.gerar_dados() == gerar.gerar_dados()


def test_repo_tem_base_de_conhecimento_e_sem_gabarito(loja):
    assert len(list((loja / "base_conhecimento" / "runbooks").glob("RB-*.md"))) == 8
    assert len(list((loja / "base_conhecimento" / "postmortems").glob("PM-*.md"))) == 5
    assert not list(loja.rglob("gabarito*"))
    assert "causa_raiz" not in "".join(p.read_text() for p in (loja / "incidentes").rglob("contexto.md"))


def test_inc005_tem_muitos_alertas_e_uma_causa(loja):
    inc = avaliar.carregar(loja / "incidentes" / "INC-005")
    assert len(inc["alertas"]) == 38


def test_ponto_de_partida_do_aluno_e_parcial(loja):
    total, maximo = avaliar.pontuar(loja)
    assert 0 < total < maximo


def test_evidencia_inventada_zera_o_ponto():
    inc = {"alertas": [{"id": "A-001"}], "deploys": [], "logs": []}
    gab = {"causa": avaliar.h("x"), "servico": avaliar.h("y"), "runbook": avaliar.h("z"), "evidencias": [avaliar.h("A-001")]}
    certo = {"causa": "x", "servico": "y", "runbook": "z", "evidencias": ["A-001"]}
    assert avaliar.pontuar_incidente(inc, gab, certo)["total"] == 5
    r = avaliar.pontuar_incidente(inc, gab, {**certo, "evidencias": ["A-001", "L999"]})
    assert r["pontos"]["evidencia"] == 0 and r["inventadas"] == ["L999"]


def test_gabarito_nao_esta_em_claro_no_repositorio():
    texto = (RAIZ / "desafios" / "incidentes" / "gabarito_hash.json").read_text(encoding="utf-8")
    assert "pool_pequeno" not in texto and "RB-01" not in texto


def test_correlacao_sem_modelo(loja):
    import viz_incidentes as viz

    inc = avaliar.carregar(loja / "incidentes" / "INC-005")
    grupos = viz.agrupar_alertas(inc["alertas"])
    assert len(grupos) == 1 and grupos[0]["total"] == 38 and len(grupos[0]["servicos"]) == 4
    linhas = viz.linha_do_tempo(avaliar.carregar(loja / "incidentes" / "INC-001"))
    assert any("DEPLOY" in x and "D-101" in x for x in linhas)
    viz.plot_incidente(avaliar.carregar(loja / "incidentes" / "INC-001"), "checkout-service", arquivo=str(loja / "x.png"))
    assert (loja / "x.png").exists()


def test_rag_local_acha_o_runbook_certo(loja):
    from rag_local import Indice, carregar_base

    idx = Indice(carregar_base(loja / "base_conhecimento"))
    assert idx.buscar("QueuePool limit connection timed out pool de conexões")[0]["id"] == "RB-01"
    assert idx.buscar("x509 certificate has expired")[0]["id"] in ("RB-03", "PM-2026-05-03")
    assert idx.buscar("SERVFAIL timeout resolvedor CoreDNS")[0]["id"] in ("RB-05", "PM-2026-09-07")
    assert idx.buscar("OOMKilled memória pods reiniciando")[0]["id"] in ("RB-02", "PM-2026-08-12")
