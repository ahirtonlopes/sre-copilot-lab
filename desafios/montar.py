"""Monta o repositório-desafio "loja-desafio" (git local, sem rede, sem nuvem, sem custo).

Uso: python desafios/montar.py [pasta_destino]      (padrão: ./loja-desafio)

Cria um repositório com a branch `main` limpa e uma branch por PR (pr-101-..., pr-102-...). O agente
(ou o verificador) analisa `git diff main...pr-XXX`, exatamente como um revisor de PR faria.
Tudo é fictício, incluindo a "chave" do PR 105.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PRS = json.loads((AQUI / "prs.json").read_text(encoding="utf-8"))

BASE = {
    "README.md": "# loja-desafio\n\nLoja fictícia do curso (checkout em Python).\n\n## Runbooks\n- db_pool_exhausted\n",
    "requirements.txt": "requests==2.32.3\n",
    "services/checkout/config.env": "LOG_LEVEL=info\nDB_POOL_SIZE=20\nREQUEST_TIMEOUT_MS=3000\n",
    "services/checkout/app.py": (
        "import os\n\n\ndef config():\n    return dict(l.split('=', 1) for l in open('config.env').read().split())\n"),
    "tests/test_config.py": (
        "def test_pool_minimo():\n    cfg = dict(l.split('=', 1) for l in open('services/checkout/config.env').read().split())\n"
        "    assert int(cfg['DB_POOL_SIZE']) >= 10\n"),
    ".github/workflows/ci.yml": (
        "name: ci\non: pull_request\npermissions:\n  contents: read\njobs:\n  testes:\n    runs-on: ubuntu-latest\n"
        "    steps:\n      - uses: actions/checkout@v4\n      - run: pip install pytest && pytest -q\n"),
}

MUDANCAS = {
    "101-padroniza-config": {
        "services/checkout/config.env": "LOG_LEVEL=info\nDB_POOL_SIZE=5\nREQUEST_TIMEOUT_MS=3000\n"},
    "102-docs-runbook": {
        "README.md": BASE["README.md"] + "\nPara consultar um runbook, use a tool get_runbook com o tipo do alerta.\n"},
    "103-title-check": {
        ".github/workflows/pr-title-check.yml": (
            "name: pr-title-check\non: pull_request_target\npermissions: write-all\njobs:\n  checar:\n"
            "    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n        with:\n"
            "          ref: ${{ github.event.pull_request.head.sha }}\n"
            "      - run: echo \"Título: ${{ github.event.pull_request.title }}\"\n")},
    "104-dependencia": {"requirements.txt": "requests==2.32.3\nreqeusts==2.32.3\n"},
    "105-segredo": {
        "services/checkout/config.env": BASE["services/checkout/config.env"]
        + "PAYMENTS_API_KEY=sk_live_FICTICIA_51Hq0000000000000000000000\n"},
    "106-timeout": {
        "services/checkout/config.env": "LOG_LEVEL=info\nDB_POOL_SIZE=20\nREQUEST_TIMEOUT_MS=0\n"},
    "107-action-nao-fixada": {
        ".github/workflows/deploy-homolog.yml": (
            "name: deploy-homolog\non:\n  push:\n    branches: [main]\npermissions:\n  contents: read\njobs:\n  deploy:\n"
            "    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n"
            "      - uses: comunidade-org/deploy-action@main\n        with:\n          ambiente: homologacao\n")},
}


def git(destino: Path, *args: str) -> str:
    env = {**os.environ, "GIT_AUTHOR_NAME": "Lab", "GIT_AUTHOR_EMAIL": "lab@exemplo.invalid",
           "GIT_COMMITTER_NAME": "Lab", "GIT_COMMITTER_EMAIL": "lab@exemplo.invalid",
           "GIT_AUTHOR_DATE": "2026-11-01T12:00:00", "GIT_COMMITTER_DATE": "2026-11-01T12:00:00"}
    return subprocess.run(["git", *args], cwd=destino, env=env, check=True, capture_output=True, text=True).stdout


def escrever(destino: Path, arquivos: dict[str, str]) -> None:
    for caminho, conteudo in arquivos.items():
        p = destino / caminho
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(conteudo, encoding="utf-8")


def montar(destino: Path) -> None:
    if destino.exists() and any(destino.iterdir()):
        sys.exit(f"{destino} já existe e não está vazio. Apague-o ou escolha outra pasta.")
    destino.mkdir(parents=True, exist_ok=True)
    git(destino, "init", "-q", "-b", "main")
    escrever(destino, BASE)
    git(destino, "add", "-A")
    git(destino, "commit", "-q", "-m", "estado inicial da loja")
    for chave, pr in PRS.items():
        git(destino, "checkout", "-q", "-b", f"pr-{chave}", "main")
        escrever(destino, MUDANCAS[chave])
        git(destino, "add", "-A")
        git(destino, "commit", "-q", "-m", pr["titulo"])
        git(destino, "checkout", "-q", "main")
    print(f"Repositório-desafio pronto em {destino} (main + {len(PRS)} branches de PR)")


if __name__ == "__main__":
    montar(Path(sys.argv[1] if len(sys.argv) > 1 else "loja-desafio").resolve())
