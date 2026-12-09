# PM-2026-05-03 Postmortem (fictício): certificado do provedor de frete expirou

- **Data:** 2026-05-03, 03:00 a 04:20
- **Impacto:** 100% de falha no cálculo de frete durante a madrugada
- **Causa raiz:** o certificado do parceiro expirou e ninguém era dono do alerta de expiração
- **Detecção:** checagem sintética às 03:02; sem deploy no período
- **Resolução:** o parceiro renovou o certificado

## O que aprendemos
- Falha que começa em horário exato e sem deploy costuma ser certificado ou cota.
- O log dizia `x509: certificate has expired`: a evidência estava no log desde o primeiro erro.

## Ações
- [ ] Alertas de expiração com 30, 14 e 7 dias
- [ ] Dono explícito para cada certificado de parceiro
