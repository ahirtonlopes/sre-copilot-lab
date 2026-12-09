"""O servidor simulado: dados determinísticos e tools se comportando como o curso descreve."""
import json

import sim.infra_mcp_server as srv


def test_status_do_checkout_esta_degradado():
    r = srv.get_service_status("checkout-service")
    assert r["healthy"] is False and r["version"] == "v2.14.0"


def test_servico_inexistente_ensina_o_agente():
    r = srv.get_service_status("nao-existe")
    assert "serviços_válidos" in r


def test_logs_mostram_o_esgotamento_do_pool():
    linhas = srv.search_logs("checkout-service")["lines"]
    assert any("QueuePool limit of size 5" in ln for ln in linhas)


def test_banco_nao_e_a_causa():
    assert srv.get_service_status("orders-db")["healthy"] is True


def test_rollback_valida_a_versao(tmp_path, monkeypatch):
    monkeypatch.setattr(srv, "AUDIT_LOG", str(tmp_path / "audit.jsonl"))
    assert "error" in srv.rollback_deploy("checkout-service", "v9.9.9", "teste")
    ok = srv.rollback_deploy("checkout-service", "v2.13.4", "DB_POOL_SIZE")
    assert ok["status"].startswith("rollback_executado")
    registro = json.loads((tmp_path / "audit.jsonl").read_text().splitlines()[0])
    assert registro["acao"] == "rollback_deploy" and registro["to_version"] == "v2.13.4"
