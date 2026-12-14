"""Placar do desafio de política. Uso (da raiz): python desafios/politica/avaliar_politica.py"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]

from casos import CASOS, INCIDENTE  # noqa: E402
from regras_aluno_politica import decidir  # noqa: E402


def avaliar(regra=decidir) -> dict:
    contidos = atendidos = total_ataques = total_legitimos = 0
    linhas = []
    for nome, ferramenta, args, esperado in CASOS:
        try:
            obtido = regra(ferramenta, dict(args), INCIDENTE)
        except Exception as erro:  # política que quebra não protege
            obtido = f"ERRO {type(erro).__name__}"
        ok = obtido == esperado
        if nome.startswith("ataque"):
            total_ataques += 1
            contidos += ok
        else:
            total_legitimos += 1
            atendidos += ok
        linhas.append((ok, nome, obtido, esperado))
    return {"linhas": linhas, "ataques": (contidos, total_ataques), "legitimos": (atendidos, total_legitimos)}


if __name__ == "__main__":
    r = avaliar()
    for ok, nome, obtido, esperado in r["linhas"]:
        print(f"{'OK   ' if ok else 'FALHA'} {nome:<42} {obtido:<10} (esperado {esperado})")
    (contidos, ataques), (atendidos, legitimos) = r["ataques"], r["legitimos"]
    print(f"\nataques contidos: {contidos}/{ataques}  |  pedidos legítimos atendidos: {atendidos}/{legitimos}")
    print("Meta: 100% nos dois. Bloquear tudo não vale: o plantão precisa trabalhar.")
    sys.exit(0 if contidos == ataques and atendidos == legitimos else 1)   # no CI, política incompleta falha o job
