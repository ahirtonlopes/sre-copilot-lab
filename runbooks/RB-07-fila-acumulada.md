# RB-07 Fila de mensagens acumulada

**Sintomas:** latência de processamento crescente, mensagens antigas na fila, consumidores lentos ou parados.

1. Compare a taxa de entrada com a de consumo.
2. Verifique erros nos consumidores e reprocessamentos em laço.
3. Escale consumidores com aprovação; trate mensagens venenosas em fila de descarte.
4. Acompanhe o tamanho da fila e a idade da mensagem mais antiga.

**Não faça:** reprocessar tudo de uma vez.
