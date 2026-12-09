# RB-01 Pool de conexões esgotado

**Sintomas:** erros 5xx e p95 altos no serviço; logs com `QueuePool limit ... reached` ou `504 aguardando conexão com o banco`; conexões ativas no banco muito abaixo do máximo.
**Causas comuns:** deploy que reduziu `DB_POOL_SIZE`; aumento de carga sem ajuste do pool.

1. Confirme nos logs o erro `QueuePool limit` e o horário de início.
2. Compare `DB_POOL_SIZE` do deploy atual com o anterior.
3. Verifique se o banco está saudável (conexões ativas baixas indicam limite no cliente, não no banco).
4. Se o deploy mudou o pool, reverta (rollback) **com aprovação do on-call**.
5. Acompanhe taxa de erro e p95 por 15 minutos.

**Não faça:** aumentar o pool sem entender a carga; reiniciar pods em massa.
