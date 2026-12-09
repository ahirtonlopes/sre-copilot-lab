# RB-04 Dependência externa lenta e tempestade de retries

**Sintomas:** p95 alto e timeouts no serviço que chama um provedor externo; logs com `upstream timeout` e `retry n/3`; CPU e conexões subindo por causa dos retries; **sem deploy relacionado**.

1. Confirme timeouts para o mesmo provedor e compare com a página de status dele.
2. Ative ou reduza o número de retries e adicione espera exponencial com *jitter* (configuração, com aprovação).
3. Se houver *circuit breaker*, abra-o para o provedor degradado e use o plano de contingência (outro provedor ou fila).
4. Comunique o impacto ao negócio e ao parceiro.
5. Acompanhe p95 e taxa de erro por 15 minutos depois da mudança.

**Não faça:** aumentar timeouts e retries sem limite (piora a tempestade).
