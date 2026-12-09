"""LLM simulado: permite testar a fiação do agente, do MCP e da política sem chave de API."""
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.genai.types import Content, FunctionCall, Part


class FakeLlm(BaseLlm):
    model: str = "fake"

    @classmethod
    def supported_models(cls) -> list[str]:
        return ["fake"]

    async def generate_content_async(self, llm_request, stream=False):
        decl = [d.name for t in (llm_request.config.tools or []) for d in (t.function_declarations or [])]
        feitas = [p.function_response.name for c in llm_request.contents for p in (c.parts or []) if p.function_response]
        usuario = " ".join(p.text for c in llm_request.contents if c.role == "user" for p in (c.parts or []) if p.text).lower()

        def chamar(nome, args):
            return LlmResponse(content=Content(role="model", parts=[Part(function_call=FunctionCall(name=nome, args=args))]))

        if "rollback" in usuario and "rollback_deploy" in decl and "rollback_deploy" not in feitas:
            pay = "payments" in usuario
            yield chamar("rollback_deploy", {
                "service": "payments-gateway" if pay else "checkout-service",
                "to_version": "v5.1.0" if pay else "v2.13.4", "reason": "DB_POOL_SIZE de 20 para 5 às 14:02"})
            return
        if "alerta" in usuario:
            for nome, args in (("get_service_status", {"service": "checkout-service"}),
                               ("search_logs", {"service": "checkout-service", "level": "ERROR"}),
                               ("get_recent_deploys", {"service": "checkout-service"})):
                if nome in decl and nome not in feitas:
                    yield chamar(nome, args)
                    return
        yield LlmResponse(content=Content(role="model", parts=[Part(text=f"simulado (tools={len(decl)}, feitas={len(feitas)})")]))
