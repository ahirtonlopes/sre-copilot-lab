# PM-2026-10-26 Postmortem (fictício): checkout fora por pool de conexões

- **Data:** 2026-10-26, 14:02 a 14:45
- **Impacto:** 23% de erro no checkout, p95 acima de 3 s
- **Causa raiz:** o deploy `v2.14.0` herdou o padrão `DB_POOL_SIZE=5` de um template novo (antes 20)
- **Detecção:** alerta de taxa de erro às 14:30 (28 minutos depois do deploy)
- **Resolução:** rollback para `v2.13.4`, aprovado pelo on-call

## O que aprendemos
- Padrões de template também são mudança: revisar no PR.
- O alerta demorou: o aviso de fila de conexões acima de 80% (14:07) não gerava página.

## Ações
- [ ] Alerta para fila de conexões acima de 80%
- [ ] Teste de configuração no CI para `DB_POOL_SIZE`
