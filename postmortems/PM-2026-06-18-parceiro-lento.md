# PM-2026-06-18 Postmortem (fictício): provedor de pagamento lento e tempestade de retries

- **Data:** 2026-06-18, 16:10 a 17:00
- **Impacto:** p95 do checkout acima de 6 s; CPU e conexões em alta
- **Causa raiz:** o provedor externo degradou e nosso cliente fazia 3 retries sem espera, multiplicando a carga
- **Detecção:** alerta de latência às 16:15; sem deploy no período
- **Resolução:** retries reduzidos e circuit breaker aberto para o provedor

## O que aprendemos
- Retry sem espera e sem limite transforma lentidão do parceiro em incidente nosso.
- A página de status do parceiro confirmou a degradação 20 minutos depois.

## Ações
- [ ] Espera exponencial com jitter
- [ ] Circuit breaker por provedor
