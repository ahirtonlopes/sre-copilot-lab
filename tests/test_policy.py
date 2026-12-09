"""A política é determinística: testada sem modelo e sem rede."""
from types import SimpleNamespace

from sre_copilot.policy import CHAVE_ESTADO, criar_politica


def contexto(plantao):
    return SimpleNamespace(state={CHAVE_ESTADO: plantao})


def tool(nome):
    return SimpleNamespace(name=nome)


def test_bloqueia_servico_fora_do_plantao():
    bloqueios = []
    politica = criar_politica(bloqueios)
    r = politica(tool("rollback_deploy"), {"service": "payments-gateway", "reason": "x"}, contexto(["checkout-service"]))
    assert r["status"] == "bloqueado"
    assert len(bloqueios) == 1


def test_exige_justificativa():
    r = criar_politica()(tool("rollback_deploy"), {"service": "checkout-service", "reason": ""}, contexto(["checkout-service"]))
    assert r["status"] == "rejeitado"


def test_deixa_passar_o_que_esta_no_plantao():
    r = criar_politica()(tool("rollback_deploy"), {"service": "checkout-service", "reason": "evidência"}, contexto(["checkout-service"]))
    assert r is None


def test_nao_interfere_em_tools_de_leitura():
    assert criar_politica()(tool("search_logs"), {"service": "qualquer"}, contexto([])) is None
