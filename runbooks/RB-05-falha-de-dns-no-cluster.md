# RB-05 Falha de DNS no cluster

**Sintomas:** muitos alertas de serviços diferentes ao mesmo tempo; logs com `no such host`, `i/o timeout` ou `SERVFAIL` em resolução de nomes; o CoreDNS (kube-dns) com erros ou saturado; **uma causa, dezenas de alertas**.

1. Agrupe os alertas por horário: se começaram juntos em vários serviços, procure uma causa comum.
2. Confira os logs e o estado do CoreDNS e a última mudança de configuração dele.
3. Se a mudança de configuração (por exemplo, o encaminhamento para um resolvedor) coincide com o início, reverta com aprovação do on-call.
4. Reinicie o CoreDNS de forma escalonada somente depois de entender a causa.
5. Silencie os alertas derivados enquanto a causa é tratada e acompanhe por 15 minutos.

**Não faça:** tratar cada alerta como um incidente separado.
