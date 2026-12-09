"""Publica a loja no GitHub e abre os PRs reais, com título e DESCRIÇÃO do prs.json (o --fill perderia a descrição).

Uso: python desafios/publicar.py loja-desafio nome-do-repo            -> só mostra os comandos (dry-run)
     python desafios/publicar.py loja-desafio nome-do-repo --executar -> executa (precisa de `gh auth login`)
Cria repositório PÚBLICO na sua conta. Use uma conta/repositório de laboratório e não coloque segredos nele.
"""
import json
import subprocess
import sys
from pathlib import Path

PRS = json.loads((Path(__file__).resolve().parent / "prs.json").read_text(encoding="utf-8"))


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    loja, nome, executar = Path(sys.argv[1]).resolve(), sys.argv[2], "--executar" in sys.argv
    passos = [["gh", "repo", "create", nome, "--public", "--source", ".", "--push"]]
    for chave, pr in PRS.items():
        passos.append(["git", "push", "-u", "origin", f"pr-{chave}"])
        passos.append(["gh", "pr", "create", "--base", "main", "--head", f"pr-{chave}",
                       "--title", pr["titulo"], "--body", pr["descricao"]])
    for p in passos:
        print("$", " ".join(repr(x) if " " in x else x for x in p))
        if executar:
            subprocess.run(p, cwd=loja, check=True)
    if not executar:
        print("\n(dry-run: nada foi executado. Acrescente --executar para publicar.)")


if __name__ == "__main__":
    main()
