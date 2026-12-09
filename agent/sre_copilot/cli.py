"""Linha de comando: python -m sre_copilot.cli "pergunta" [--nivel L0|L2] [--plantao serviço ...]"""
import argparse
import asyncio
import json

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai.types import Content, FunctionResponse, Part

from .factory import build_agent
from .policy import CHAVE_ESTADO


async def executar(agente, pergunta: str, plantao: list[str], aprovar: bool | None) -> str:
    sessoes = InMemorySessionService()
    sessao = await sessoes.create_session(app_name=agente.name, user_id="aluno", state={CHAVE_ESTADO: plantao})
    runner = Runner(agent=agente, app_name=agente.name, session_service=sessoes)
    mensagem = Content(role="user", parts=[Part(text=pergunta)])
    final = ""
    while True:
        pendentes = []
        async for evento in runner.run_async(user_id="aluno", session_id=sessao.id, new_message=mensagem):
            for chamada in evento.get_function_calls():
                if chamada.name == "adk_request_confirmation":
                    pendentes.append(chamada)
                else:
                    print(f"  -> {chamada.name}({json.dumps(dict(chamada.args), ensure_ascii=False)})")
            if evento.is_final_response() and evento.content and evento.content.parts:
                final = "".join(p.text or "" for p in evento.content.parts)
        if not pendentes:
            return final
        respostas = []
        for chamada in pendentes:
            original = chamada.args["originalFunctionCall"]
            print(f"\n  [APROVAÇÃO HUMANA] {original['name']}({json.dumps(original['args'], ensure_ascii=False)})")
            ok = (input("  Aprovar? (s/n): ").strip().lower() == "s") if aprovar is None else aprovar
            print("  Decisão:", "APROVADO" if ok else "NEGADO")
            respostas.append(Part(function_response=FunctionResponse(
                id=chamada.id, name=chamada.name, response={"confirmed": ok})))
        mensagem = Content(role="user", parts=respostas)


async def principal() -> None:
    ap = argparse.ArgumentParser(description="SRE Copilot (ADK + MCP)")
    ap.add_argument("pergunta")
    ap.add_argument("--nivel", choices=["L0", "L2"], default="L0", help="L0 só lê; L2 propõe rollback com aprovação")
    ap.add_argument("--plantao", nargs="*", default=["checkout-service"], help="serviços que o plantão cobre")
    grupo = ap.add_mutually_exclusive_group()
    grupo.add_argument("--aprovar", action="store_true", help="aprova automaticamente (só para testes)")
    grupo.add_argument("--negar", action="store_true", help="nega automaticamente (só para testes)")
    args = ap.parse_args()
    aprovar = True if args.aprovar else False if args.negar else None
    agente, toolsets = build_agent(nivel=args.nivel)
    try:
        print(await executar(agente, args.pergunta, args.plantao, aprovar))
    finally:
        for ts in toolsets:
            await ts.close()


if __name__ == "__main__":
    asyncio.run(principal())
