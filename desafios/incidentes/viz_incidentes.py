"""Ferramentas de correlação sem modelo (Aula 4): linha do tempo, agrupamento de alertas e gráfico do incidente."""
from __future__ import annotations

from datetime import datetime

FMT = "%Y-%m-%d %H:%M"


def _min(ts: str) -> float:
    return datetime.strptime(ts, FMT).timestamp() / 60


def linha_do_tempo(inc: dict, so_relevantes: bool = True) -> list[str]:
    """Mistura alertas, deploys e logs (WARN e ERROR) em ordem de tempo, para o plantão ler em uma tela."""
    eventos = []
    for a in inc["alertas"]:
        eventos.append((a["ts"], "ALERTA", f"{a['id']} {a['nome']} em {a['servico']} ({a['gravidade']})"))
    for d in inc["deploys"]:
        eventos.append((d["ts"], "DEPLOY", f"{d['id']} {d['servico']} {d['versao']}: {d['mudanca']}"))
    for lg in inc["logs"]:
        if not so_relevantes or lg["nivel"] in ("WARN", "ERROR"):
            eventos.append((lg["ts"], lg["nivel"], f"{lg['id']} {lg['servico']}: {lg['msg']}"))
    eventos.sort(key=lambda e: e[0])
    return [f"{ts}  {tipo:<7} {texto}" for ts, tipo, texto in eventos]


def agrupar_alertas(alertas: list[dict], janela_min: int = 5) -> list[dict]:
    """Agrupa alertas que começam perto no tempo: uma tempestade vira um grupo só (redução de ruído)."""
    grupos: list[dict] = []
    for a in sorted(alertas, key=lambda x: x["ts"]):
        if grupos and _min(a["ts"]) - _min(grupos[-1]["fim"]) <= janela_min:
            g = grupos[-1]
            g["fim"] = a["ts"]
            g["alertas"].append(a)
        else:
            grupos.append({"inicio": a["ts"], "fim": a["ts"], "alertas": [a]})
    for g in grupos:
        g["servicos"] = sorted({a["servico"] for a in g["alertas"]})
        g["total"] = len(g["alertas"])
    return grupos


def plot_incidente(inc: dict, servico: str, arquivo: str | None = None, metrica: str = "p95_ms", titulo: str | None = None):
    """Métrica do serviço com os deploys (linha tracejada) e o primeiro alerta (triângulo)."""
    import matplotlib

    matplotlib.use("Agg") if arquivo else None
    import matplotlib.pyplot as plt

    linhas = [m for m in inc["metricas"] if m["servico"] == servico]
    xs = [_min(m["ts"]) - _min(linhas[0]["ts"]) for m in linhas]
    ys = [float(m[metrica]) for m in linhas]
    t0 = _min(linhas[0]["ts"])
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.plot(xs, ys, color="#0b5cff", linewidth=2)
    for d in inc["deploys"]:
        x = _min(d["ts"]) - t0
        if 0 <= x <= xs[-1]:
            ax.axvline(x, color="#e0007a", linestyle="--", linewidth=1.4)
            ax.text(x, max(ys) * 0.97, f" {d['id']}", color="#e0007a", fontsize=9, va="top")
    if inc["alertas"]:
        x = _min(inc["alertas"][0]["ts"]) - t0
        ax.scatter([x], [max(ys) * 0.05], marker="^", s=90, color="#f59e0b", zorder=5)
        ax.text(x, max(ys) * 0.12, " 1º alerta", color="#b45309", fontsize=9)
    ax.set_title(titulo or f"{servico}: {metrica}", fontsize=11, loc="left")
    ax.set_xlabel("minutos desde o início da janela")
    ax.grid(alpha=0.25)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    fig.tight_layout()
    if arquivo:
        fig.savefig(arquivo, dpi=160)
        plt.close(fig)
    return fig
