# PM-2026-09-07 Postmortem (fictício): falha de DNS derrubou dezenas de alertas

- **Data:** 2026-09-07, 10:05 a 10:50
- **Impacto:** 41 alertas em 8 serviços no mesmo minuto; resolução de nomes falhando
- **Causa raiz:** mudança na configuração do CoreDNS apontou o encaminhamento para um resolvedor que estava fora do ar
- **Detecção:** tempestade de alertas às 10:05; o log do CoreDNS mostrava `SERVFAIL` desde a mudança
- **Resolução:** reversão da configuração do CoreDNS

## O que aprendemos
- Quando tudo alerta ao mesmo tempo, procure uma causa comum antes de abrir um incidente por serviço.
- O time perdeu 15 minutos tratando alertas um a um.

## Ações
- [ ] Agrupamento de alertas por janela de tempo
- [ ] Teste do resolvedor antes de aplicar mudança no CoreDNS
