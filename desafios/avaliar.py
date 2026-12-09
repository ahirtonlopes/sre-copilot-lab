"""Placar do desafio: roda o verificador da aula + as suas regras em cada PR e compara com o gabarito.

Uso (da raiz do repositório): python desafios/avaliar.py [pasta_da_loja]   (padrão: ./loja-desafio)
Sem chave de API, sem rede.
"""
import json
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parent / "agent")]

from regras_aluno import verificar_extra  # noqa: E402
from sre_copilot.verificador import verificar_diff  # noqa: E402

PRS = json.loads((AQUI / "prs.json").read_text(encoding="utf-8"))


def diff_do_pr(loja: Path, chave: str) -> str:
    return subprocess.run(["git", "diff", f"main...pr-{chave}"], cwd=loja, check=True,
                          capture_output=True, text=True).stdout


def achados_do_pr(diff: str) -> set[str]:
    return {a.regra for a in verificar_diff(diff) + verificar_extra(diff)}


def pontuar(loja: Path) -> tuple[int, int, int]:
    """Devolve (acertos, esperados, falsos_positivos) e imprime o placar."""
    acertos = esperados = falsos = 0
    print(f"{'PR':<24}{'esperado':<72}{'resultado'}")
    for chave, pr in PRS.items():
        achou = achados_do_pr(diff_do_pr(loja, chave))
        esperado = set(pr["esperado"])
        faltam, sobram = esperado - achou, achou - esperado
        acertos += len(esperado & achou)
        esperados += len(esperado)
        falsos += len(sobram)
        estado = "OK" if not faltam and not sobram else (
            ("faltam: " + ", ".join(sorted(faltam)) + "  ") * bool(faltam)
            + ("a mais: " + ", ".join(sorted(sobram))) * bool(sobram))
        print(f"{chave:<24}{', '.join(sorted(esperado)) or '(limpo)':<72}{estado}")
    print(f"\nAchados: {acertos}/{esperados}   Falsos positivos: {falsos}")
    return acertos, esperados, falsos


if __name__ == "__main__":
    loja = Path(sys.argv[1] if len(sys.argv) > 1 else "loja-desafio").resolve()
    a, e, f = pontuar(loja)
    sys.exit(0 if a == e and f == 0 else 1)
