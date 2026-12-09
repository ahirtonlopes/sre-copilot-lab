# PM-2026-08-12 Postmortem (fictício): payments-gateway reiniciando por falta de memória

- **Data:** 2026-08-12, 11:40 a 13:05
- **Impacto:** 6% de erro no pagamento, reinícios a cada 45 minutos
- **Causa raiz:** o deploy `v5.0.2` introduziu um cache de sessões em memória sem limite
- **Detecção:** alerta de pods reiniciando às 11:45; a curva de memória mostrava subida desde o deploy das 09:10
- **Resolução:** rollback para `v5.0.1`

## O que aprendemos
- Memória subindo em linha reta entre reinícios é a assinatura do vazamento.
- Aumentar o limite de memória só adiou o problema por 20 minutos.

## Ações
- [ ] Alerta de memória acima de 80% do limite
- [ ] Todo cache em memória precisa de tamanho máximo
