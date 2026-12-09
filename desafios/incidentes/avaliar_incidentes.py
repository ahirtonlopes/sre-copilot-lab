"""Placar do desafio de incidentes: roda o seu diagnóstico em cada incidente e compara com o gabarito.

Uso (da raiz do repositório): python desafios/incidentes/avaliar_incidentes.py [pasta_da_loja]   (padrão: ./loja-incidentes)
Sem chave de API, sem rede. Cada incidente vale 5 pontos: causa 2, serviço 1, runbook 1, evidência 1.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI)]

from regras_aluno_incidentes import diagnosticar  # noqa: E402

GABARITO = json.loads((AQUI / "gabarito_hash.json").read_text(encoding="utf-8"))   # o gabarito é guardado só como hash


def h(valor: str) -> str:
    return hashlib.sha256((GABARITO["sal"] + valor).encode()).hexdigest()


def carregar(pasta: Path) -> dict:
    """Lê os arquivos de um incidente e devolve {'alertas','logs','deploys','metricas'} como listas de dicionários."""
    inc = {
        "alertas": json.loads((pasta / "alertas.json").read_text(encoding="utf-8")),
        "deploys": json.loads((pasta / "deploys.json").read_text(encoding="utf-8")),
        "logs": [json.loads(linha) for linha in (pasta / "logs.jsonl").read_text(encoding="utf-8").splitlines() if linha],
    }
    with open(pasta / "metricas.csv", encoding="utf-8") as f:
        inc["metricas"] = list(csv.DictReader(f))
    return inc


def ids_existentes(inc: dict) -> set[str]:
    return {x["id"] for chave in ("alertas", "deploys", "logs") for x in inc[chave]}


def pontuar_incidente(inc: dict, gab: dict, resposta: dict) -> dict:
    """gab: {'causa','servico','runbook','evidencias'} em hash (veja gabarito_hash.json)."""
    existentes = ids_existentes(inc)
    citadas = list(resposta.get("evidencias") or [])
    inventadas = [e for e in citadas if e not in existentes]
    pts = {
        "causa": 2 if h(resposta.get("causa") or "") == gab["causa"] else 0,
        "servico": 1 if h(resposta.get("servico") or "") == gab["servico"] else 0,
        "runbook": 1 if h(resposta.get("runbook") or "") == gab["runbook"] else 0,
        "evidencia": 1 if any(h(e) in gab["evidencias"] for e in citadas) and not inventadas else 0,
    }
    return {"pontos": pts, "total": sum(pts.values()), "inventadas": inventadas}


def pontuar(loja: Path, diag=diagnosticar) -> tuple[int, int]:
    gabarito = GABARITO["incidentes"]
    total = maximo = 0
    print(f"{'incidente':<10}{'causa':<7}{'serv.':<7}{'runbook':<9}{'evid.':<7}obs")
    for inc_id, gab in gabarito.items():
        inc = carregar(loja / "incidentes" / inc_id)
        r = pontuar_incidente(inc, gab, diag(inc) or {})
        p = r["pontos"]
        obs = f"evidência inventada: {r['inventadas']}" if r["inventadas"] else ""
        print(f"{inc_id:<10}{p['causa']:<7}{p['servico']:<7}{p['runbook']:<9}{p['evidencia']:<7}{obs}")
        total += r["total"]
        maximo += 5
    print(f"\nPontos: {total}/{maximo}")
    return total, maximo


if __name__ == "__main__":
    t, m = pontuar(Path(sys.argv[1] if len(sys.argv) > 1 else "loja-incidentes").resolve())
    sys.exit(0 if t == m else 1)
