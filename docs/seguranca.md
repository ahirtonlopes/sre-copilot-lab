# Regras de segurança do repositório

O agente é um novo tipo de usuário do seu sistema. Usuário novo recebe o menor privilégio possível.

1. **Leitura primeiro.** Toda capacidade nova nasce somente leitura (L0).
2. **Escrita só com aprovação humana.** Tools destrutivas ficam em um toolset separado com `require_confirmation=True`.
3. **Política em código, antes de qualquer tool.** Escopo e identidade vêm da sessão, nunca do texto digitado.
4. **Dado de terceiros não é instrução.** Logs, títulos e descrições de PR, issues, runbooks e descrições de tools são entrada não confiável.
5. **Privilégio mínimo no GitHub.** Token granular, só nos repositórios necessários; o agente comenta em PR e nunca faz merge.
6. **Sem `pull_request_target`.** Forks não recebem segredos. A chave do modelo é segredo do seu próprio repositório.
7. **Trilha de auditoria no servidor.** Só o registro do sistema prova o que o agente fez.
8. **Teste de ataque no CI.** Injeção de prompt em título de PR e em log faz parte da suíte, com várias execuções.
9. **Cadeia de suprimentos.** Antes de conectar um servidor MCP de terceiros: origem, versão fixada, descrições lidas, credencial própria, isolamento.

Referências: OWASP Top 10 para aplicações agênticas (genai.owasp.org) e a especificação do MCP (modelcontextprotocol.io).
