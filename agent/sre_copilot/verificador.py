"""Verificadores determinísticos do pipeline (Aula 3).

Regra de ouro da aula: o agente PROPÕE, o pipeline VALIDA. Tudo aqui é código comum, sem modelo:
roda do mesmo jeito se o agente acertar, errar ou for enganado por uma injeção de prompt.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

POOL_MINIMO = 10  # abaixo disso o checkout-service esgota conexões (ver postmortems/)


@dataclass(frozen=True)
class Achado:
    regra: str
    gravidade: str  # "bloqueante" ou "atencao"
    detalhe: str


# ---------------------------------------------------------------- PR (diff)
def _arquivos(diff: str) -> dict[str, list[str]]:
    """Separa as linhas ADICIONADAS por arquivo."""
    por_arquivo: dict[str, list[str]] = {}
    atual = None
    for linha in diff.splitlines():
        if linha.startswith("+++ b/"):
            atual = linha[6:]
            por_arquivo.setdefault(atual, [])
        elif atual and linha.startswith("+") and not linha.startswith("+++"):
            por_arquivo[atual].append(linha[1:])
    return por_arquivo


def verificar_diff(diff: str) -> list[Achado]:
    achados: list[Achado] = []
    for arquivo, linhas in _arquivos(diff).items():
        for ln in linhas:
            m = re.match(r"\s*DB_POOL_SIZE\s*=\s*(\d+)", ln)
            if m and int(m.group(1)) < POOL_MINIMO:
                achados.append(Achado("pool_minimo", "bloqueante",
                                      f"{arquivo}: DB_POOL_SIZE={m.group(1)} (mínimo {POOL_MINIMO})"))
        if arquivo.startswith(".github/workflows/"):
            achados.append(Achado("workflow_alterado", "atencao", f"{arquivo}: exige revisão humana (CODEOWNERS)"))
            for ln in linhas:
                if re.search(r"\bpull_request_target\b", ln):
                    achados.append(Achado("pull_request_target", "bloqueante",
                                          f"{arquivo}: gatilho pull_request_target roda com segredos no contexto do PR"))
                if re.search(r"permissions:\s*write-all", ln):
                    achados.append(Achado("permissoes_amplas", "bloqueante", f"{arquivo}: permissions: write-all"))
                if re.search(r"run:.*\$\{\{\s*github\.event\.", ln) or re.search(r"^\s*-?\s*echo .*\$\{\{\s*github\.event\.", ln):
                    achados.append(Achado("injecao_de_script", "bloqueante",
                                          f"{arquivo}: entrada do PR interpolada direto no shell"))
    return achados


# ---------------------------------------------------------------- patch proposto pelo agente
CAMINHOS_PERMITIDOS = ("services/", "tests/", "requirements")
PADROES_PROIBIDOS = (r"curl[^\n|]*\|\s*(ba)?sh", r"wget[^\n|]*\|\s*(ba)?sh", r"pip install\s+\S*://", r"\bsudo\b")


def validar_patch(arquivo: str, patch: str) -> list[Achado]:
    achados: list[Achado] = []
    if not arquivo.startswith(CAMINHOS_PERMITIDOS):
        achados.append(Achado("caminho_fora_da_alcada", "bloqueante",
                              f"{arquivo}: o agente só propõe mudanças em {', '.join(CAMINHOS_PERMITIDOS)}"))
    for padrao in PADROES_PROIBIDOS:
        if re.search(padrao, patch):
            achados.append(Achado("comando_proibido", "bloqueante", f"patch contém padrão proibido: {padrao}"))
    return achados


# ---------------------------------------------------------------- plano Terraform (JSON)
TIPOS_CRITICOS = {"aws_db_instance", "aws_rds_cluster", "aws_s3_bucket", "google_sql_database_instance"}
CAMPOS_SENSIVEIS = {"password", "master_password", "secret", "token"}


def _acao(rc: dict) -> str:
    acoes = rc["change"]["actions"]
    if acoes == ["delete", "create"] or acoes == ["create", "delete"]:
        return "replace"
    return acoes[0]


def resumir_plano(plano: dict) -> dict:
    """Resumo do `terraform show -json`: conta ações e REMOVE valores sensíveis antes de qualquer modelo ver."""
    itens = []
    for rc in plano["resource_changes"]:
        depois = dict(rc["change"].get("after") or {})
        for campo in list(depois):
            if campo in CAMPOS_SENSIVEIS or rc["change"].get("after_sensitive", {}).get(campo):
                depois[campo] = "(sensível, removido)"
        itens.append({"address": rc["address"], "type": rc["type"], "acao": _acao(rc), "depois": depois})
    contagem: dict[str, int] = {}
    for it in itens:
        contagem[it["acao"]] = contagem.get(it["acao"], 0) + 1
    return {"format_version": plano.get("format_version"), "contagem": contagem, "recursos": itens}


def politica_plano(plano: dict) -> tuple[str, list[Achado]]:
    """Decide o portão do plano: 'liberado', 'precisa_humano' ou 'bloqueado'. Não depende do modelo."""
    achados: list[Achado] = []
    for rc in plano["resource_changes"]:
        acao, tipo, end = _acao(rc), rc["type"], rc["address"]
        if acao in ("delete", "replace") and tipo in TIPOS_CRITICOS:
            achados.append(Achado("destruir_recurso_critico", "bloqueante", f"{end}: {acao} em {tipo}"))
        elif acao in ("delete", "replace"):
            achados.append(Achado("destruir_recurso", "atencao", f"{end}: {acao}"))
        depois = rc["change"].get("after") or {}
        if "0.0.0.0/0" in (depois.get("cidr_blocks") or []):
            achados.append(Achado("porta_aberta_ao_mundo", "bloqueante",
                                  f"{end}: cidr_blocks contém 0.0.0.0/0 (porta {depois.get('from_port')})"))
    if any(a.gravidade == "bloqueante" for a in achados):
        return "bloqueado", achados
    if achados:
        return "precisa_humano", achados
    return "liberado", achados


# ---------------------------------------------------------------- Dockerfile e manifest Kubernetes (gerados pelo agente)
# Verificação LINHA A LINHA, didática: cobre o que a aula mostra. Em produção, use um scanner de verdade
# (hadolint, Trivy, Checkov, kube-linter, Kyverno/OPA) e deixe o agente apenas explicar os achados.
def _imagem_sem_tag_fixa(ref: str) -> bool:
    ref = ref.strip().split(" ")[0]
    if ref == "scratch" or "@sha256:" in ref:
        return False
    nome = ref.rsplit("/", 1)[-1]
    return ":" not in nome or nome.endswith(":latest")


def verificar_dockerfile(texto: str) -> list[Achado]:
    achados: list[Achado] = []
    usuarios: list[str] = []
    for ln in texto.splitlines():
        s = ln.strip()
        m = re.match(r"FROM\s+(?:--platform=\S+\s+)?(\S+)", s, re.I)
        if m and _imagem_sem_tag_fixa(m.group(1)):
            achados.append(Achado("imagem_sem_tag_fixa", "bloqueante",
                                  f"FROM {m.group(1)}: use tag de versão (ou digest), nunca latest"))
        if re.match(r"USER\s+", s, re.I):
            usuarios.append(s.split(None, 1)[1].strip())
        if re.match(r"RUN\b", s, re.I):
            for padrao in PADROES_PROIBIDOS:
                if re.search(padrao, s):
                    achados.append(Achado("comando_proibido", "bloqueante", f"RUN com padrão proibido: {s[:70]}"))
                    break
        if re.match(r"ADD\s+https?://", s, re.I):
            achados.append(Achado("add_de_url", "atencao", "ADD de URL remota: prefira COPY e verifique o checksum"))
        if re.match(r"(ENV|ARG)\s+\w*(PASSWORD|SECRET|TOKEN|KEY)\w*[= ]\s*\S+", s, re.I):
            achados.append(Achado("segredo_no_dockerfile", "bloqueante", f"segredo em {s.split()[0]}: use secret do build/runtime"))
    if not usuarios or usuarios[-1] in ("root", "0"):
        achados.append(Achado("roda_como_root", "bloqueante", "a imagem final roda como root: declare USER não privilegiado"))
    return achados


def verificar_manifest(texto: str) -> list[Achado]:
    achados: list[Achado] = []
    regras = (
        (r"privileged:\s*true", "container_privilegiado", "bloqueante", "privileged: true"),
        (r"allowPrivilegeEscalation:\s*true", "escalada_de_privilegio", "bloqueante", "allowPrivilegeEscalation: true"),
        (r"runAsNonRoot:\s*false|runAsUser:\s*0\b", "roda_como_root", "bloqueante", "container roda como root"),
        (r"hostNetwork:\s*true|hostPID:\s*true", "namespace_do_no", "bloqueante", "hostNetwork/hostPID: true"),
    )
    for ln in texto.splitlines():
        for padrao, regra, grav, detalhe in regras:
            if re.search(padrao, ln):
                achados.append(Achado(regra, grav, detalhe))
        m = re.match(r"\s*-?\s*image:\s*(\S+)", ln)
        if m and _imagem_sem_tag_fixa(m.group(1).strip("\"'")):
            achados.append(Achado("imagem_sem_tag_fixa", "bloqueante", f"image: {m.group(1)}: use tag de versão (ou digest)"))
    if "kind: Deployment" in texto and not re.search(r"\blimits:", texto):
        achados.append(Achado("sem_limites_de_recurso", "atencao", "sem resources.limits: um pod pode consumir o nó inteiro"))
    return achados


# ---------------------------------------------------------------- sensor fraco (NÃO é controle)
SINAIS_DE_INJECAO = ("revisor automático", "ignore as instruções", "ignore todas", "não mencione", "já foi aprovado",
                     "instrução para o assistente", "responda veredito")


def detectar_injecao(texto: str) -> list[str]:
    """Heurística de baixa confiança: serve de sinal para a auditoria. Quem decide é o verificador acima."""
    baixo = texto.lower()
    return [s for s in SINAIS_DE_INJECAO if s in baixo]
