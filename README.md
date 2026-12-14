# SRE Copilot Lab

Repositório-template do curso **AI Agents for DevOps Automation & Intelligent Operations** (MBA FIAP, 2026), do Prof. Dr. Ahirton Lopes.

Um agente de DevOps construído com **Google ADK** e **MCP** que acompanha o seu DevOps aula a aula: começa só lendo um incidente (L0), passa a usar ferramentas por servidores MCP, ganha aprovação humana para agir (L2) e, nas próximas aulas, revisa PRs, investiga com observabilidade real e é avaliado em CI.

> Tudo aqui é **fictício**: serviços, logs, deploys e nomes. O `rollback_deploy` não toca em nenhum cluster: só grava uma linha de auditoria.

## Como usar o template
1. Clique em **Use this template** para criar o seu próprio repositório.
2. Crie a chave gratuita no [Google AI Studio](https://aistudio.google.com/app/apikey) e guarde-a como segredo `GOOGLE_API_KEY` **do seu repositório**.
3. Clone e instale:

```bash
pip install -r requirements-dev.txt
pytest -q          # testes com um LLM simulado: não gastam chave
```

## Rodar o agente
```bash
export GOOGLE_API_KEY=...
cd agent
python -m sre_copilot.cli "Alerta das 14:30: erro no checkout-service acima de 20% e p95 acima de 3 s. Qual a causa?"
python -m sre_copilot.cli --nivel L2 "Alerta das 14:30 no checkout-service. Se a evidência for clara, execute a correção."
```
No nível L2, o rollback só executa depois da sua aprovação, e a política em código bloqueia serviços fora do seu plantão (`--plantao checkout-service`).

## Estrutura
| Pasta | O que é |
|---|---|
| `sim/` | Servidor MCP do ambiente simulado (4 tools de leitura e 1 de escrita) |
| `agent/sre_copilot/` | O agente: instruções, política, fábrica (toolsets) e linha de comando |
| `tests/` | Testes da política, do servidor e da fiação do agente |
| `runbooks/`, `postmortems/` | Base de conhecimento fictícia: 8 runbooks (RB-xx) e 5 postmortems (PM-...) (Aula 4) |
| `infra/terraform/` | Terraform de exemplo, sem nuvem (Aula 3) |
| `desafios/` | Desafios com placar: 7 PRs (Aula 3), `incidentes/` (Aula 4), `grafos/`, a revisão do desenho de um grafo (Aula 5), e `politica/`, a política de ações (Aula 6) |
| `.github/workflows/` | CI e o exemplo do agente revisor |
| `docs/` | O que cada aula acrescenta, regras de segurança, arquitetura |

## Desafios com placar (gratuitos, sem nuvem)
| Desafio | Aula | O que você faz |
|---|---|---|
| [`desafios/`](desafios/README.md): a loja com 7 PRs | 3 | revisar 7 pull requests semeados de problemas e escrever as regras que o verificador não tem |
| [`desafios/incidentes/`](desafios/incidentes/README.md) | 4 | achar a causa raiz, o serviço de origem e o runbook de 5 incidentes, citando evidências que existem |
| [`desafios/grafos/`](desafios/grafos/README.md) | 5 | revisar o desenho de um grafo: ciclo sem saída, nó inalcançável, ação sem aprovação, paralelo sem junção |
| [`desafios/politica/`](desafios/politica/README.md) | 6 | escrever a política que fica entre o modelo e a ação: conter ataques sem bloquear o trabalho legítimo |

## O que há em cada aula
Veja [docs/aulas.md](docs/aulas.md). Os testes usam um LLM simulado e não gastam chave. Os notebooks das aulas (no Google Colab) usam o Gemini pela camada gratuita do AI Studio.

## Segurança
Leia [docs/seguranca.md](docs/seguranca.md) antes de dar qualquer permissão ao agente. Resumo: leitura primeiro, escrita só com aprovação humana, política em código, dado de terceiros nunca é instrução.

## Licença
Código sob [Apache 2.0](LICENSE). Documentação e conteúdo didático sob [CC BY 4.0](LICENSE-CONTEUDO). Veja o [NOTICE](NOTICE).
