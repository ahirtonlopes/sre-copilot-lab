# RB-02 Vazamento de memória e OOMKilled

**Sintomas:** pods reiniciando em intervalos regulares; logs com `OOMKilled` ou `out of memory`; memória subindo linearmente entre reinícios; erro intermitente, não total.
**Causas comuns:** cache em memória sem limite; objetos retidos; deploy recente.

1. Confirme `OOMKilled` e a recorrência dos reinícios.
2. Veja a curva de memória: subida contínua desde um deploy aponta para vazamento introduzido nele.
3. Se houver deploy recente no mesmo serviço, reverta (rollback) **com aprovação do on-call**.
4. Como paliativo, reinicie pods de forma escalonada (nunca todos juntos) e acompanhe.
5. Abra tarefa para limitar o cache e criar alerta de memória acima de 80% do limite.

**Não faça:** apenas aumentar o limite de memória (adia o problema).
