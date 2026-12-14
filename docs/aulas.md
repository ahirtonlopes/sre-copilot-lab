# O que cada aula acrescenta

O repositório evolui junto com o curso. Cada aula tem um marco (tag) com o estado do código ao final dela.

| Aula | Tema | Nível | O que entra no repositório | Status |
|---|---|---|---|---|
| 1 | Fundamentos | L0 | `sim/` (ambiente simulado), agente somente leitura | incluído |
| 2 | Tools, MCP e toolchain | L0 a L2 | servidor MCP, `tool_filter`, aprovação humana, política em código, auditoria, testes | incluído |
| 3 | CI/CD e IaC | L1 | CI com lint e testes, Terraform de exemplo, agente que revisa PR e plano; o pipeline valida | incluído (`verificador.py`, `review.py`, `sim/ci_fixtures.py`, `agent-review.yml.exemplo`, `infra/`) |
| 4 | Observabilidade e AIOps | L1 | triagem de incidente com RAG sobre 8 runbooks e 5 postmortems, correlação sem modelo, verificador de evidência, traces e memória | incluído (`desafios/incidentes/`, `runbooks/`, `postmortems/`) |
| 5 | Multiagente, workflows em grafo e A2A | L2 | desafio `desafios/grafos/` (revisão do desenho de um grafo). No notebook da aula: `Workflow` do ADK 2.0 com especialistas em paralelo e `JoinNode`, rota por severidade, aprovação humana (`RequestInput`) e um especialista exposto via A2A (`google-adk[a2a]`); aprovação por GitHub Environments | incluído (desafio); o fluxo multiagente vive no notebook |
| 6 | Produção, segurança e governança | L2 para L3 | desafio `desafios/politica/` (política entre o modelo e a ação). No notebook da aula: três ataques, plugin com `before_tool_callback`, aprovação humana, teste de regressão e placar antes e depois | incluído (desafio); os ataques vivem no notebook |

## Projeto final
Cada aluno escolhe **uma capacidade nova** para o seu SRE Copilot, com:
1. a tool ou o agente novo, no nível de autonomia mais baixo que resolva o problema;
2. testes que passam no CI (inclusive um teste da política);
3. uma nota curta: o pior caso, e que controle impede o estrago.
