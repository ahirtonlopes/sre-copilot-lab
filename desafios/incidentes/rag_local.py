"""Busca local e gratuita sobre runbooks e postmortems (Aula 4): TF-IDF com cosseno, sem chave e sem rede.

É o 'plano A' do RAG da aula: serve para ver como funciona recuperar trechos com id citável.
O 'plano B' (embeddings do Gemini) está no notebook e usa a mesma interface de busca.
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from pathlib import Path


def _tokens(texto: str) -> list[str]:
    sem_acento = unicodedata.normalize("NFD", texto.lower())
    sem_acento = "".join(c for c in sem_acento if unicodedata.category(c) != "Mn")
    return [t for t in re.findall(r"[a-z0-9_]+", sem_acento) if len(t) > 2]


def doc_id(arquivo: Path) -> str:
    m = re.match(r"(RB-\d+|PM-\d{4}-\d{2}-\d{2})", arquivo.stem)
    return m.group(1) if m else arquivo.stem


def carregar_base(pasta: Path) -> list[dict]:
    """Um trecho por seção/parágrafo; cada trecho guarda o id do documento (RB-xx ou PM-...), para citar."""
    trechos = []
    for arq in sorted(Path(pasta).rglob("*.md")):
        texto = arq.read_text(encoding="utf-8")
        titulo = texto.splitlines()[0].lstrip("# ").strip()
        partes = [p.strip() for p in re.split(r"\n\s*\n", texto) if p.strip()]
        for i, parte in enumerate(partes):
            trechos.append({"id": doc_id(arq), "titulo": titulo, "trecho": i, "texto": parte if i else parte})
    return trechos


class Indice:
    def __init__(self, trechos: list[dict]):
        self.trechos = trechos
        docs = [Counter(_tokens(t["titulo"] + " " + t["texto"])) for t in trechos]
        n = len(docs)
        df: Counter = Counter()
        for d in docs:
            df.update(d.keys())
        self.idf = {t: math.log((n + 1) / (c + 1)) + 1 for t, c in df.items()}
        self.vetores = [self._vetor(d) for d in docs]

    def _vetor(self, contagem: Counter) -> dict[str, float]:
        v = {t: (1 + math.log(c)) * self.idf.get(t, 0) for t, c in contagem.items() if t in self.idf}
        norma = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {t: x / norma for t, x in v.items()}

    def buscar(self, consulta: str, k: int = 3) -> list[dict]:
        q = self._vetor(Counter(_tokens(consulta)))
        pontos = [(sum(q.get(t, 0) * x for t, x in v.items()), i) for i, v in enumerate(self.vetores)]
        vistos, saida = set(), []
        for pts, i in sorted(pontos, reverse=True):
            t = self.trechos[i]
            if t["id"] in vistos or pts <= 0:
                continue
            vistos.add(t["id"])
            saida.append({"id": t["id"], "titulo": t["titulo"], "score": round(pts, 3), "texto": t["texto"]})
            if len(saida) == k:
                break
        return saida
