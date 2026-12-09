"""Lint e testes de verdade sobre um patch proposto pelo agente (Aula 3).

O pipeline aplica o patch em uma CÓPIA temporária do projeto e roda `ruff` (lint) e `pytest` (testes).
Nada aqui é decidido por modelo: é a mesma coisa que o CI faria. O agente só propõe o patch.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path


def _rodar(cmd: list[str], cwd: Path) -> tuple[bool, str]:
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=120,
                       env={**os.environ, "NO_COLOR": "1"})
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def rodar_checks(projeto: dict[str, str], patch: dict[str, str]) -> dict[str, tuple[bool, str]]:
    """projeto: {caminho: conteúdo} atual. patch: {caminho: novo conteúdo}. Devolve {"lint": (ok, saída), "testes": (ok, saída)}."""
    arquivos = {**projeto, **patch}
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        for caminho, conteudo in arquivos.items():
            alvo = raiz / caminho
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_text(conteudo, encoding="utf-8")
        resultado: dict[str, tuple[bool, str]] = {}
        py = [c for c in arquivos if c.endswith(".py")]
        ruff = [sys.executable, "-m", "ruff", "check", "--isolated", "--select", "E9,F", "--no-cache", "--output-format", "concise", *py]
        resultado["lint"] = _rodar(ruff, raiz) if py else (True, "sem arquivos .py")
        resultado["testes"] = _rodar([sys.executable, "-m", "pytest", "-q", "--color=no", "-p", "no:cacheprovider"], raiz)
        return resultado
